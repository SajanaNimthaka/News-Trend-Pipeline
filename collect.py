import hashlib
import json
import os

import feedparser
import psycopg

URL = "http://www.adaderana.lk/rss.php"
DB_URL = os.getenv("DB_URL", "postgresql://postgres:localdev123@localhost:5433/news")

feed = feedparser.parse(URL)
print(f"Found {len(feed.entries)} articles")

new_count = 0
with psycopg.connect(DB_URL) as conn:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS raw_articles (
            id TEXT PRIMARY KEY,
            source TEXT NOT NULL,
            payload JSONB NOT NULL,
            collected_at TIMESTAMPTZ DEFAULT now()
        )
    """)

    for item in feed.entries:
        link = item.get("link")
        if not link:
            continue
        article_id = hashlib.sha256(link.encode()).hexdigest()
        result = conn.execute(
            """INSERT INTO raw_articles (id, source, payload)
               VALUES (%s, %s, %s)
               ON CONFLICT (id) DO NOTHING""",
            (article_id, "adaderana", json.dumps(item, default=str)),
        )
        new_count += result.rowcount

print(f"Saved {new_count} new articles")