import os
from google import genai
from data_skill import get_market_context
from dotenv import load_dotenv

load_dotenv()

def get_trading_decision():
    """
    Reads the trading rules from SKILL.md, fetches live market data,
    and queries the LLM for a trading decision.
    """
    try:
        with open("SKILL.md", "r") as f:
            skill_prompt = f.read()
    except FileNotFoundError:
        skill_prompt = "You are a professional options trader. Output a trade setup if conditions are met."

    market_data = get_market_context()
    
    prompt = f"""
    {skill_prompt}
    
    CRITICAL INSTRUCTION: You MUST use the following raw API data instead of screenshots. 
    Analyze the EMAs, RSI, and VWAP exactly as your rules dictate.
    
    {market_data}
    """
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "Error: No API key found in .env."
        
    client = genai.Client(api_key=api_key)
    
    try:
        print("Sending market data to LLM for synthesis...")
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"Error analyzing data: {e}"

if __name__ == "__main__":
    print(get_trading_decision())
