from fastapi import FastAPI, Depends, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from . import models, database, ingestion, analyzer, broker

# Create tables
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Indian Market News Analyser")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

def fetch_and_analyze_task(db: Session):
    print("Starting background fetch and analyze task...")
    news_items = ingestion.fetch_live_news(limit_per_feed=2)
    market_state = ingestion.fetch_market_state()
    
    for item in news_items:
        # Check if news already exists
        existing = db.query(models.NewsItem).filter(models.NewsItem.link == item["link"]).first()
        if existing:
            continue
            
        # 1. Save News
        db_news = models.NewsItem(**item)
        db.add(db_news)
        db.commit()
        db.refresh(db_news)
        
        # 2. Analyze
        print(f"Analyzing: {db_news.title}")
        analysis_result = analyzer.analyze_news_macro_impact(item, market_state)
        
        # 3. Save Insights
        db_insight = models.MacroInsight(
            news_id=db_news.id,
            core_fact=analysis_result.get("news_parsing", {}).get("core_fact"),
            credibility_score=analysis_result.get("news_parsing", {}).get("credibility_score"),
            directional_surprise=analysis_result.get("news_parsing", {}).get("directional_surprise"),
            directly_affected_indicators=analysis_result.get("directly_affected_indicators", []),
            cross_asset_implications=analysis_result.get("cross_asset_implications", {}),
            second_order_effects=analysis_result.get("second_order_effects")
        )
        db.add(db_insight)
        db.commit()
        db.refresh(db_insight)
        
        # 4. Save Trade Ideas
        trade_ideas = analysis_result.get("trade_ideas", [])
        for trade in trade_ideas:
            # Need to handle potential missing keys if LLM output isn't perfect
            db_trade = models.TradeIdea(
                insight_id=db_insight.id,
                instrument=trade.get("instrument"),
                us_ticker=trade.get("us_ticker"),
                direction=trade.get("direction"),
                entry_level=trade.get("entry_level"),
                target_level=trade.get("target_level"),
                stop_loss=trade.get("stop_loss"),
                expected_holding_period=trade.get("expected_holding_period"),
                sizing_recommendation=trade.get("sizing_recommendation"),
                conviction_score=trade.get("conviction_score"),
                thesis=trade.get("thesis"),
                what_would_invalidate=trade.get("what_would_invalidate")
            )
            db.add(db_trade)
        db.commit()
    print("Background task completed.")

@app.post("/trigger-analysis")
def trigger_analysis(background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    background_tasks.add_task(fetch_and_analyze_task, db)
    return {"message": "Analysis triggered in the background"}

@app.get("/insights")
def get_insights(db: Session = Depends(get_db), limit: int = 10):
    # Fetch latest insights with relationships
    insights = db.query(models.MacroInsight).order_by(models.MacroInsight.analyzed_at.desc()).limit(limit).all()
    
    result = []
    for insight in insights:
        result.append({
            "insight_id": insight.id,
            "analyzed_at": insight.analyzed_at,
            "news": {
                "title": insight.news.title,
                "source": insight.news.source,
                "link": insight.news.link
            },
            "macro_insight": {
                "core_fact": insight.core_fact,
                "directional_surprise": insight.directional_surprise,
                "directly_affected_indicators": insight.directly_affected_indicators,
                "cross_asset_implications": insight.cross_asset_implications,
                "second_order_effects": insight.second_order_effects
            },
            "trade_ideas": [
                {
                    "id": t.id,
                    "instrument": t.instrument,
                    "us_ticker": t.us_ticker,
                    "direction": t.direction,
                    "entry": t.entry_level,
                    "target": t.target_level,
                    "stop": t.stop_loss,
                    "thesis": t.thesis,
                    "execution_status": t.execution_status
                } for t in insight.trade_ideas
            ]
        })
    return result

@app.post("/execute-trade/{trade_id}")
def execute_trade_endpoint(trade_id: int, db: Session = Depends(get_db)):
    trade = db.query(models.TradeIdea).filter(models.TradeIdea.id == trade_id).first()
    if not trade:
        raise HTTPException(status_code=404, detail="Trade not found")
        
    if not trade.us_ticker:
        raise HTTPException(status_code=400, detail="No US Ticker available for this trade")
        
    if trade.execution_status == "FILLED":
        raise HTTPException(status_code=400, detail="Trade already executed")
        
    try:
        # Default to 1 share for paper trading demonstration
        order = broker.execute_trade(ticker=trade.us_ticker, direction=trade.direction, qty=1)
        
        # Update DB status
        trade.execution_status = "FILLED"
        db.commit()
        return {"message": "Trade executed successfully", "order_id": order.id, "status": trade.execution_status}
    except Exception as e:
        trade.execution_status = "FAILED"
        db.commit()
        raise HTTPException(status_code=400, detail=str(e))
