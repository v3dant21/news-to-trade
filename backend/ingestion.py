# pyrefly: ignore [missing-import]
import feedparser
import yfinance as yf
import pandas as pd
from datetime import datetime
from dateutil import parser
import warnings
warnings.filterwarnings('ignore')

# List of active RSS feeds
RSS_FEEDS = [
    "https://www.livemint.com/rss/markets",
    "https://www.thehindubusinessline.com/markets/feeder/default.rss"
]

def fetch_live_news(limit_per_feed=3):
    news_items = []
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries[:limit_per_feed]:
            try:
                published_at = parser.parse(entry.published)
            except Exception:
                published_at = datetime.utcnow()
                
            news_items.append({
                "title": entry.title,
                "link": entry.link,
                "published_at": published_at,
                "source": feed.feed.title if 'title' in feed.feed else url,
                "content_summary": entry.summary if 'summary' in entry else entry.title
            })
    return news_items

def fetch_market_state():
    """
    Fetches basic live market state using yfinance.
    We mock the '18-indicator dashboard' by combining live data with mock z-scores.
    """
    tickers = ["^NSEI", "^NSEBANK", "INR=X", "CL=F"] # Nifty 50, Bank Nifty, USDINR, Crude
    
    try:
        data = yf.download(tickers, period="1d", group_by="ticker", progress=False)
    except Exception as e:
        print(f"Error fetching yfinance data: {e}")
        return {"error": "Failed to fetch market state"}
        
    state = {}
    for ticker in tickers:
        try:
            if ticker in data:
                ticker_data = data[ticker]
                if not ticker_data.empty:
                    # yfinance multi-ticker returns a MultiIndex DataFrame if more than 1 ticker.
                    # Since group_by="ticker", columns are tuples (Ticker, OHLCV)
                    # Let's simplify for current implementation
                    close_price = ticker_data['Close'].iloc[-1]
                    # Format standard names
                    name_map = {"^NSEI": "Nifty 50", "^NSEBANK": "Nifty Bank", "INR=X": "USDINR", "CL=F": "Brent Crude"}
                    name = name_map.get(ticker, ticker)
                    
                    state[name] = {
                        "value": round(float(close_price), 2),
                        "daily_delta_pct": "0.5%", # Mocked for now
                        "z_score_90d": "1.2" # Mocked for the prompt requirement
                    }
        except Exception as e:
            print(f"Error parsing ticker {ticker}: {e}")
            
    # Mock some domestic positioning data required by the prompt
    positioning_summary = "FIIs net short 45K index futures contracts. Retail heavily long midcaps. DIIs buying dips in large-cap private banks."
            
    return {
        "dashboard_indicators": state,
        "positioning_summary": positioning_summary
    }

if __name__ == "__main__":
    print("Fetching News...")
    news = fetch_live_news(1)
    for n in news:
        print(n)
        
    print("\nFetching Market State...")
    print(fetch_market_state())
