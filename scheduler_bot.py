import schedule
import time
import subprocess
import datetime

def run_reporter():
    print(f"⏰ [{datetime.datetime.now()}] Waktunya lapor! Menjalankan reporter.py...")
    subprocess.run(["python", "reporter.py"])

schedule.every().day.at("09:00").do(run_reporter) # Laporan Pagi
schedule.every().day.at("16:00").do(run_reporter) # Laporan Sore

print("🤖 BOT JADWAL AKTIF!")
print("Menunggu jam 09:00 dan 16:00 untuk kirim laporan ke Telegram...")
print("Jangan tutup terminal ini ya!")

while True:
    schedule.run_pending()
    time.sleep(1)