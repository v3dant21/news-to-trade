import yfinance as yf
import pandas as pd
import pandas_ta as ta

def fetch_indicator_data(ticker="^NSEI", interval="5m", period="5d"):
    """Fetches OHLCV data and calculates EMA, RSI, and VWAP."""
    df = yf.download(ticker, period=period, interval=interval, progress=False)
    
    if df.empty:
        return f"Error: No data found for {ticker} at {interval} interval."

    # If yfinance returns multi-index columns, flatten them
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)

    # Calculate EMAs
    df['EMA_9'] = ta.ema(df['Close'], length=9)
    df['EMA_20'] = ta.ema(df['Close'], length=20)
    df['EMA_50'] = ta.ema(df['Close'], length=50)
    
    # Calculate RSI
    df['RSI'] = ta.rsi(df['Close'], length=14)
    
    # Calculate VWAP
    # VWAP requires high, low, close, volume and needs an anchored or standard calculation
    # pandas_ta calculates daily VWAP automatically if DateTime index is provided
    df['VWAP'] = ta.vwap(high=df['High'], low=df['Low'], close=df['Close'], volume=df['Volume'])
    
    # Drop rows where indicators couldn't be calculated
    df = df.dropna(subset=['EMA_9', 'EMA_20', 'EMA_50', 'RSI'])
    
    # Return the last 5 candles for immediate context
    last_5 = df.tail(5)
    
    markdown = f"### {ticker} - {interval} Chart Data (Last 5 Candles)\n\n"
    markdown += "| Time (IST) | Close | Vol | 9 EMA | 20 EMA | 50 EMA | RSI | VWAP |\n"
    markdown += "|---|---|---|---|---|---|---|---|\n"
    
    for idx, row in last_5.iterrows():
        # Convert index to IST time string if applicable
        time_str = idx.strftime('%m-%d %H:%M')
        close = round(row['Close'], 2)
        vol = int(row['Volume'])
        ema9 = round(row['EMA_9'], 2)
        ema20 = round(row['EMA_20'], 2)
        ema50 = round(row['EMA_50'], 2)
        rsi = round(row['RSI'], 2)
        vwap = round(row['VWAP'], 2) if pd.notna(row['VWAP']) else 'N/A'
        
        markdown += f"| {time_str} | {close} | {vol} | {ema9} | {ema20} | {ema50} | {rsi} | {vwap} |\n"
        
    return markdown

def get_market_context():
    """Compiles 5m and 15m data into a single text block to feed to Claude."""
    context = "## MARKET DATA INPUT FOR ANALYSIS\n\n"
    context += fetch_indicator_data(ticker="^NSEI", interval="15m", period="5d") + "\n"
    context += fetch_indicator_data(ticker="^NSEI", interval="5m", period="5d") + "\n"
    
    # Placeholder for NSE Option Chain logic
    context += "### Option Chain Data\n"
    context += "*(NSE Option Chain API integration goes here. For now, assume PCR=0.9, Highest Call OI at 22500, Highest Put OI at 22000)*\n"
    
    return context

if __name__ == "__main__":
    print(get_market_context())
