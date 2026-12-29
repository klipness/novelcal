import json
import os
import urllib.request
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["DISCORD_BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["DISCORD_CHANNEL_ID"].strip()
OUTPUT_PATH = "latest_news.json"


def extract_text(msg: dict) -> str:
    parts = []
    if msg.get("content"):
        parts.append(msg["content"])
    for emb in msg.get("embeds", []):
        if emb.get("title"):
            parts.append(emb["title"])
        if emb.get("description"):
            parts.append(emb["description"])
        for field in emb.get("fields", []):
            name = (field.get("name") or "").strip()
            val = (field.get("value") or "").strip()
            if name:
                parts.append(name)
            if val:
                parts.append(val)
        footer = (emb.get("footer") or {}).get("text")
        if footer:
            parts.append(footer)
    return "\n".join(parts).strip()


def main():
    url = f"https://discord.com/api/v10/channels/{CHANNEL_ID}/messages?limit=10"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bot {TOKEN}",
            "User-Agent": "DiscordBot (https://github.com, 1.0)",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        messages = json.loads(resp.read().decode("utf-8"))

    target = None
    for msg in messages:
        text = extract_text(msg)
        if "경제 뉴스" in text and "루블" in text:
            target = (msg, text)
            break

    if not target:
        print("경제 뉴스 메시지를 찾지 못했습니다. (채널에 팔로우된 최신 글이 있는지 확인하세요)")
        return

    msg, text = target
    kst = timezone(timedelta(hours=9))
    payload = {
        "messageId": str(msg.get("id", "")),
        "timestamp": msg.get("timestamp", ""),
        "updatedAt": datetime.now(kst).isoformat(timespec="seconds"),
        "rawText": text,
    }

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"latest_news.json 업데이트 완료 (messageId={payload['messageId']})")


if __name__ == "__main__":
    main()