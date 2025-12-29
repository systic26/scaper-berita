import pandas as pd
import requests
import os
from datetime import datetime

TELEGRAM_TOKEN = ""
TELEGRAM_CHAT_ID = ""
GEMINI_API_KEY = ""

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except:
        pass

def get_ai_summary(text_berita):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={GEMINI_API_KEY}"
    
    prompt = f"""
    Kamu adalah analis saham profesional.
    Berikut adalah ringkasan berita pasar terbaru (Judul & Isi Singkat).
    
    Tugasmu:
    1. Analisis sentimen pasar (Bullish/Bearish) dalam 1 kalimat.
    2. Rangkum inti sari berita dalam 3 poin penting saja.
    3. Sebutkan saham/emiten yang disebut.
    
    Data Berita:
    {text_berita}
    """
    
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    
    try:
        r = requests.post(url, json=payload, headers={'Content-Type': 'application/json'})
        if r.status_code == 200:
            return r.json()['candidates'][0]['content']['parts'][0]['text']
        else:
            print(f"⚠️ Google API Error {r.status_code}: {r.text}")
            return None
    except Exception as e:
        print(f"⚠️ Connection Error: {e}")
        return None

if __name__ == "__main__":
    print("🤖 Reporter Bot (Hemat Kuota)...")
    
    if not os.path.exists("market_data_live.csv"):
        print("❌ File CSV belum ada. Jalankan scraper dulu!")
        exit()

    try:
        df = pd.read_csv("market_data_live.csv", on_bad_lines='skip')
        
        if df.empty:
            print("⚠️ Data masih kosong.")
            exit()

        latest = df.tail(20)
        
        text_gabungan = ""
        has_content = 'Content' in df.columns

        for index, row in latest.iterrows():
            judul = row['Title']
            isi = str(row['Content'])[:1000] if has_content else "Isi tidak tersedia."
            text_gabungan += f"- JUDUL: {judul}\n  ISI: {isi}...\n\n"

        print(f"📊 Mengirim {len(latest)} berita ke AI...")
        summary = get_ai_summary(text_gabungan)
        
        jam = datetime.now().strftime('%H:%M')
        
        if summary:
            msg = f"🚀 *MARKET UPDATE {jam}* (AI)\n\n{summary}\n\n_🤖 StockIntel AI_"
        else:
            msg = f"⚠️ *MARKET UPDATE {jam}* (Manual Limit)\nAI Error/Limit Habis. Berita Terbaru:\n\n{text_gabungan[:800]}..."

        print("📨 Mengirim ke Telegram...")
        send_telegram(msg)
        print("✅ Selesai.")

    except Exception as e:
        print(f"❌ Error Script: {e}")