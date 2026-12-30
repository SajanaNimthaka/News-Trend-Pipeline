import feedparser

URL = "http://www.adaderana.lk/rss.php"

feed = feedparser.parse(URL)
print(f"Found {len(feed.entries)} articles")

for item in feed.entries[:10]:
    print(item.get("title"), "|", item.get("link"))