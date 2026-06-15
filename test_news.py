from backend.ingestion import fetch_live_news
import json

news = fetch_live_news(3)
for n in news:
    n['published_at'] = str(n['published_at'])
with open("test_news_output.json", "w") as f:
    json.dump(news, f, indent=2)
