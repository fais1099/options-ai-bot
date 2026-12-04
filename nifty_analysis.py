import os
import time
import requests
import yfinance as yf
from google import genai

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"].strip()
GEMINI_KEY = os.environ["GEMINI_API_KEY"].strip()

def get_market_data():
    nifty = yf.download("^NSEI", period="15d", interval="1d", progress=False)
    banknifty = yf.download("^NSEBANK", period="15d", interval="1d", progress=False)
    
    nifty_text = nifty[["Open", "High", "Low", "Close"]].tail(10).to_string()
    bn_text = banknifty[["Open", "High", "Low", "Close"]].tail(10).to_string()
    
    return nifty_text, bn_text

def analyze_with_ai(nifty_data, bn_data):
    client = genai.Client(api_key=GEMINI_KEY)
    prompt = f"""
    நீ ஒரு experienced Indian Stock Market Technical Analyst. கீழே உள்ள Nifty 50 மற்றும் Bank Nifty-யின் கடந்த 10 நாள் OHLC data-வை Price Action அடிப்படையில் analyze செய்:

    1. Overall Trend (Bullish / Bearish / Sideways)
    2. Key Support & Resistance Levels (Exact numbers)
    3. Recent Candlestick & Price Action Observation
    
    குறிப்பு: Buy/Sell recommendation கொடுக்காதே; educational technical levels மட்டும் சுருக்கமாக Telegram format-ல் கொடு.

    NIFTY 50 Data:
    {nifty_data}

    BANK NIFTY Data:
    {bn_data}
    """
    models_to_try = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-3.5-flash"]
    
    for model_name in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt
                )
                return response.text
            except Exception as e:
                print(f"{model_name} attempt {attempt+1} failed: {e}")
                time.sleep(5)
                
    return "⚠️ Google AI server temporarily busy-a iruku. Konjam neram kazhichu try pannunga."

def send_telegram(message):
    tg_url = "https://" + "api.telegram.org" + f"/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message[:4000]
    }
    res = requests.post(tg_url, data=payload)
    print("Telegram Status:", res.status_code)

if __name__ == "__main__":
    print("Fetching Nifty & Bank Nifty data...")
    nifty_df, bn_df = get_market_data()
    report = analyze_with_ai(nifty_df, bn_df)
    send_telegram(report)
