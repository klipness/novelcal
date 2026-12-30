import json
import os
import re
import urllib.request
from datetime import datetime, timezone, timedelta

TOKEN = os.environ["DISCORD_BOT_TOKEN"].strip()
CHANNEL_ID = os.environ["DISCORD_CHANNEL_ID"].strip()
OUTPUT_PATH = "latest_news.json"


def clean_markdown(text: str) -> str:
    # 디스코드 커스텀 이모지(<:name:id>, <a:name:id>) 제거
    text = re.sub(r"<a?:[^:]+:\d+>", "", text)
    # 굵게(**), 밑줄(__), 취소선(~~), 인라인 코드(`) 기호 제거
    text = re.sub(r"[*_`~]+", "", text)
    return text.strip()


def extract_text(msg: dict) -> str:
    parts = []
    if msg.get("content"):
        parts.append(clean_markdown(msg["content"]))
    for emb in msg.get("embeds", []):
        if emb.get("title"):
            parts.append(clean_markdown(emb["title"]))
        if emb.get("description"):
            parts.append(clean_markdown(emb["description"]))
        for field in emb.get("fields", []):
            name = clean_markdown(field.get("name") or "")
            val = clean_markdown(field.get("value") or "")
            if name:
                parts.append(name)
            if val:
                parts.append(val)
        footer = clean_markdown((emb.get("footer") or {}).get("text") or "")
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