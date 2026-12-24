import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote

QUERIES = [
    "site:fortnite.com/news Fortnite",
    "Fortnite FNCS competitive news",
    "Fortnite update event news"
]

news = []
seen = set()

for query in QUERIES:
    url = (
        "https://news.google.com/rss/search?q="
        + quote(query)
        + "&hl=en-US&gl=US&ceid=US:en"
    )

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=20) as response:
            root = ET.fromstring(response.read())

        for item in root.findall(".//item"):
            title = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            description = item.findtext("description", "").strip()
            pub_date = item.findtext("pubDate", "")

            if not title or not link or link in seen:
                continue

            seen.add(link)

            try:
                date = parsedate_to_datetime(pub_date)
                date_text = date.astimezone(timezone.utc).isoformat()
            except Exception:
                date_text = datetime.now(timezone.utc).isoformat()

            description = re.sub(
                r"<[^>]+>", "", description
            ).strip()

            news.append({
                "title": title,
                "description": description[:400],
                "url": link,
                "date": date_text,
                "category": "Fortnite"
            })

    except Exception as error:
        print(f"Не удалось загрузить новости: {error}")

news.sort(key=lambda item: item["date"], reverse=True)

with open("news.json", "w", encoding="utf-8") as file:
    json.dump(news[:50], file, ensure_ascii=False, indent=2)

print(f"Сохранено новостей: {min(len(news), 50)}")
