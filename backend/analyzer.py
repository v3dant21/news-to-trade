import json
import os
from dotenv import load_dotenv
from google import genai
# pyrefly: ignore [missing-import]
from google.genai import types

load_dotenv()

def analyze_news_macro_impact(news_item, market_state):
    """
    Uses Gemini LLM to analyze the news item according to the Senior Macro Strategist prompt.
    """
    # Load API key from environment variable
    api_key = os.environ.get("GEMINI_API_KEY", "DUMMY_KEY")
    if api_key == "DUMMY_KEY":
        print("WARNING: GEMINI_API_KEY environment variable is not set. Returning mock response.")
        return get_mock_analysis_response()

    client = genai.Client(api_key=api_key)
    
    system_prompt = """
    You are a senior macro strategist at a top-tier Indian multi-strategy hedge fund. 
    Given (1) the Indian news headline or corporate/regulatory announcement, (2) the current state of a 18-indicator Indian macro dashboard with values, daily deltas, and z-scores vs trailing 90-day mean, and (3) the current domestic cross-asset positioning summary, produce a structured macro response.

    1. news_parsing: Extract the core domestic fact, the directional surprise vs consensus (with consensus number or RBI expectation cited where applicable), and a credibility_score (1-10) for the source/media outlet.
    2. directly_affected_indicators: Array of Indian market indicators with expected_direction (UP/DOWN/UNCHANGED), expected_magnitude_bps_or_pct, and time_horizon (intraday/days/weeks).
    3. cross_asset_implications: Structured object with directional calls and one-line rationale across:
       - Fixed Income & Rates
       - FX
       - Equities
       - Commodities & Flows
       - Credit
    4. trade_ideas: 3 to 5 specific, actionable expressions utilizing Indian instruments. Each trade must include: instrument, us_ticker (A valid US-listed ETF or ADR ticker that closely proxies the Indian instrument, e.g. INDA for Nifty 50, EPI, SMIN, HDB, IBN, etc.), direction (Long/Short), entry_level, target_level, stop_loss, expected_holding_period, sizing_recommendation, conviction_score (1-10), thesis, what_would_invalidate.
    5. second_order_effects: One paragraph on the consensus retail or DII/FII reaction that the broader Indian market is likely to get wrong, and how to position for that specific divergence.

    Be highly precise, context-aware of RBI/SEBI frameworks, and use absolute institutional language. No hedging language. No "it depends."
    Return ONLY a valid JSON object matching the requested structure.
    """
    
    prompt = f"""
    (1) News Headline / Announcement:
    Source: {news_item.get('source')}
    Title: {news_item.get('title')}
    Summary: {news_item.get('content_summary')}
    
    (2) 18-indicator Macro Dashboard Data (Sampled):
    {json.dumps(market_state.get('dashboard_indicators', {}), indent=2)}
    
    (3) Domestic Cross-Asset Positioning Summary:
    {market_state.get('positioning_summary', '')}
    """

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                response_mime_type="application/json",
            ),
        )
        # Parse the JSON response
        return json.loads(response.text)
    except Exception as e:
        print(f"Error during LLM analysis: {e}")
        return get_mock_analysis_response()

def get_mock_analysis_response():
    """Fallback if API key isn't set or generation fails."""
    return {
      "news_parsing": {
        "core_fact": "India inflation drops to 4.5%, below RBI estimate.",
        "directional_surprise": "Dovish surprise vs consensus 4.8%.",
        "credibility_score": 9
      },
      "directly_affected_indicators": [
        {
          "indicator": "10-year G-Sec",
          "expected_direction": "DOWN",
          "expected_magnitude_bps_or_pct": "5-7 bps",
          "time_horizon": "intraday"
        }
      ],
      "cross_asset_implications": {
        "Fixed Income & Rates": "Rally across the curve. 10Y to test 6.95%.",
        "FX": "USDINR stable, minor appreciation bias to 82.90.",
        "Equities": "Nifty Bank outperformance as cost of funds expectations ease.",
        "Commodities & Flows": "FII debt flows expected to accelerate.",
        "Credit": "AAA corporate spreads to compress further."
      },
      "trade_ideas": [
        {
          "instrument": "Nifty Bank Futures (Current Month)",
          "us_ticker": "HDB",
          "direction": "Long",
          "entry_level": "47200",
          "target_level": "48500",
          "stop_loss": "46800",
          "expected_holding_period": "1 week",
          "sizing_recommendation": "4% risk budget",
          "conviction_score": 8,
          "thesis": "Rate sensitive financials to front-run RBI easing cycle repricing.",
          "what_would_invalidate": "Sudden crude oil spike above $90/bbl."
        }
      ],
      "second_order_effects": "Retail will likely chase mid-cap industrials assuming growth support, ignoring stretched valuations. Position for this by fading mid-cap rallies and rotating firmly into high-quality private banking names."
    }
