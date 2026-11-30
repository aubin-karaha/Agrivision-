import os
import requests
from app import get_days

TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CITIES = [c.strip() for c in os.getenv("ALERT_CITIES", "Kigali").split(",")]


def send(text):
    res = requests.post(
        f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        json={"chat_id": CHAT_ID, "text": text},
        timeout=10,
    )
    res.raise_for_status()


def main():
    msgs = []
    for city in CITIES:
        name, days = get_days(city)
        for d in days[:7]:
            if d["alert"]:
                msgs.append(f"{name} - {d['date']}: {d['advice']}")
    if msgs:
        send("\n".join(msgs))


if __name__ == "__main__":
    main()
    
