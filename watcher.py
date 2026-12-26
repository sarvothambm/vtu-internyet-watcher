import os
import requests
from playwright.sync_api import sync_playwright

URL = "https://vtu.internyet.in/internships?internshipType=Free&internshipMode=Remote&sortBy=latest"
STATE_FILE = "last_seen.txt"
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]


def send_telegram(text: str):
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    requests.post(
        api_url,
        json={"chat_id": CHAT_ID, "text": text, "disable_web_page_preview": False},
        timeout=15,
    ).raise_for_status()


def fetch_latest_title() -> str:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, wait_until="networkidle", timeout=60000)
        page.wait_for_selector("article:first-child header", timeout=30000)
        text = page.locator("article:first-child header").inner_text().strip()
        browser.close()
        return " ".join(text.split())


def main():
    latest = fetch_latest_title()
    previous = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            previous = f.read().strip()

    if latest and latest != previous:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            f.write(latest)
        if previous and previous != "init":
            send_telegram(f"🚨 New VTU Free + Remote Internship:\n\n{latest}\n\n{URL}")
        else:
            send_telegram(f"✅ Watcher started! Current #1 listing:\n\n{latest}\n\n{URL}")
    else:
        print("No change:", latest)


if __name__ == "__main__":
    main()
