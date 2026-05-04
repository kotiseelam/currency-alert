import requests
import time
from dotenv import load_dotenv
import os

load_dotenv()

# --- Your config ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
FROM_CURRENCY = "CAD"
TO_CURRENCY = "INR"

ALERT_THRESHOLD = 0.5   # alert when rate rises 0.5%
CHECK_EVERY = 300        # check every 5 minutes (300 seconds)

def get_rate(from_currency, to_currency):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{from_currency}{to_currency}=X"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    data = response.json()
    rate = data["chart"]["result"][0]["meta"]["regularMarketPrice"]
    return rate


def send_message(bot_token, chat_id, message):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    response = requests.post(url, json={
        "chat_id": chat_id,
        "text": message
    })
    print("Message sent!" if response.ok else "Failed to send")


# --- Step 1: Get baseline rate when script starts ---
baseline = get_rate(FROM_CURRENCY, TO_CURRENCY)
print(f"Baseline rate: 1 {FROM_CURRENCY} = {baseline} {TO_CURRENCY}")
send_message(BOT_TOKEN, CHAT_ID, f"🚀 Bot started!\nBaseline: 1 {FROM_CURRENCY} = {baseline} {TO_CURRENCY}")

# --- Step 2: Loop forever ---
while True:
    time.sleep(CHECK_EVERY)   # wait 5 minutes
    
    current = get_rate(FROM_CURRENCY, TO_CURRENCY)
    change = ((current - baseline) / baseline) * 100
    
    print(f"Current: {current} | Change: {change:.2f}%")
    
    if change >= ALERT_THRESHOLD:
        send_message(BOT_TOKEN, CHAT_ID, 
            f"💰 Best time to send money!\n\n"
            f"1 {FROM_CURRENCY} = {current} {TO_CURRENCY}\n"
            f"Rate risen by {change:.2f}% 📈\n\n"
            f"Baseline was: {baseline}"
        )