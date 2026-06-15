from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
import datetime
from .database import Base

class NewsItem(Base):
    __tablename__ = "news_items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    link = Column(String, unique=True, index=True)
    published_at = Column(DateTime)
    source = Column(String)
    content_summary = Column(Text)
    
    insights = relationship("MacroInsight", back_populates="news", cascade="all, delete-orphan", uselist=False)

class MacroInsight(Base):
    __tablename__ = "macro_insights"

    id = Column(Integer, primary_key=True, index=True)
    news_id = Column(Integer, ForeignKey("news_items.id"))
    analyzed_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    core_fact = Column(Text)
    credibility_score = Column(Integer)
    directional_surprise = Column(Text)
    
    directly_affected_indicators = Column(JSON)
    cross_asset_implications = Column(JSON)
    second_order_effects = Column(Text)
    
    news = relationship("NewsItem", back_populates="insights")
    trade_ideas = relationship("TradeIdea", back_populates="insight", cascade="all, delete-orphan")

class TradeIdea(Base):
    __tablename__ = "trade_ideas"

    id = Column(Integer, primary_key=True, index=True)
    insight_id = Column(Integer, ForeignKey("macro_insights.id"))
    
    instrument = Column(String)
    us_ticker = Column(String, default="")
    direction = Column(String)
    entry_level = Column(String)
    target_level = Column(String)
    stop_loss = Column(String)
    expected_holding_period = Column(String)
    sizing_recommendation = Column(String)
    conviction_score = Column(Integer)
    thesis = Column(Text)
    what_would_invalidate = Column(Text)
    
    execution_status = Column(String, default="PENDING")

    insight = relationship("MacroInsight", back_populates="trade_ideas")
