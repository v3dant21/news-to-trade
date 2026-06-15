import os
import requests
from dotenv import load_dotenv

load_dotenv()

def get_alpaca_headers():
    api_key = os.getenv("ALPACA_API_KEY", "your-alpaca-key-here")
    secret_key = os.getenv("ALPACA_SECRET_KEY", "your-alpaca-secret-here")
    
    if api_key == "your-alpaca-key-here":
        return None
        
    return {
        "APCA-API-KEY-ID": api_key,
        "APCA-API-SECRET-KEY": secret_key,
        "accept": "application/json",
        "content-type": "application/json"
    }

def execute_trade(ticker: str, direction: str, qty: int = 1):
    headers = get_alpaca_headers()
    if not headers:
        raise Exception("Alpaca API keys not configured in .env")
        
    base_url = os.getenv("ALPACA_ENDPOINT", "https://paper-api.alpaca.markets").rstrip('/')
    if base_url.endswith('/v2'):
        base_url = base_url[:-3]
        
    side = 'buy' if direction.lower() == 'long' else 'sell'
    
    payload = {
        "symbol": ticker,
        "qty": str(qty),
        "side": side,
        "type": "market",
        "time_in_force": "gtc"
    }
    
    try:
        response = requests.post(
            f"{base_url}/v2/orders",
            json=payload,
            headers=headers
        )
        data = response.json()
        if not response.ok:
            raise Exception(data.get("message", "Unknown error"))
            
        class MockOrder:
            def __init__(self, id):
                self.id = id
        return MockOrder(data.get("id"))
    except Exception as e:
        raise Exception(f"Alpaca Order Failed: {e}")
