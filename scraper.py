import asyncio
import csv
import os
import re
from playwright.async_api import async_playwright
from datetime import datetime

CSV_FILENAME = "market_data_live.csv"

KEYWORDS_MARKET = [
    "saham", "ihsg", "emiten", "ipo", "dividen", "rups", "bursa", 
    "sekuritas", "investor", "trading", "profit", "laba", "rugi", 
    "reksadana", "etf", "waran", "rights issue", "buyback", "stock", 
    "market", "equity", "capital", "ara", "arb", "cuan", "boncos", 
    "transaksi", "volume", "asing", "net buy", "net sell", "broker",
  
    "rupiah", "dolar", "kurs", "usd", "idr", "valas",
    "the fed", "suku bunga", "bi rate", "inflasi", "resesi",
    "obligasi", "sukuk", "bond", "yield"
]

BLACKLIST = [
    "promo", "diskon", "belanja", "voucher", "murah", "flash sale",
    "gratis", "hadiah", "giveaway", "serbu", "cashback",

    "seleb", "artis", "viral", "judi", "slot", "gacor", 
    "polisi", "tewas", "kriminal", "kecelakaan", "bencana", "banjir",
    "zodiak", "ramalan", "wisata", "kuliner", "resep", "obat",
    "pembunuhan", "narkoba", "ditangkap", "timnas"
]

SOURCES = [
    {"name": "IDX News", "url": "https://www.idx.co.id/id/berita/berita-pengumuman", "selector": ".news-title"},
    {"name": "Bank Indonesia", "url": "https://www.bi.go.id/id/publikasi/ruang-media/news-release/Default.aspx", "selector": ".news-title"},
    {"name": "OJK Pers", "url": "https://ojk.go.id/id/berita-dan-kegiatan/siaran-pers/Default.aspx", "selector": ".title-news"},
    
    {"name": "CNBC Market", "url": "https://www.cnbcindonesia.com/market", "selector": "article h2"},
    {"name": "Kontan Investasi", "url": "https://investasi.kontan.co.id/", "selector": ".list-berita h1"},
    {"name": "Bisnis Market", "url": "https://market.bisnis.com/", "selector": ".art-title a"},
    {"name": "Investor.id", "url": "https://investor.id/market", "selector": ".col-title h3"},
    {"name": "IDN Financials", "url": "https://www.idnfinancials.com/id/news", "selector": ".title a"},
    {"name": "Emiten News", "url": "https://www.emitennews.com/", "selector": ".post-title a"},
    {"name": "Bareksa", "url": "https://www.bareksa.com/berita", "selector": "h5"},
    {"name": "Stockbit Snips", "url": "https://snips.stockbit.com/", "selector": "h3"},
    {"name": "Pasardana", "url": "http://pasardana.id/", "selector": ".post-title a"},
    {"name": "Infovesta", "url": "https://www.infovesta.com/index/news", "selector": ".news-title"},

    {"name": "Kompas Money", "url": "https://money.kompas.com/market", "selector": ".article__title"},
    {"name": "Detik Finance", "url": "https://finance.detik.com/bursa-dan-valas", "selector": ".media__title a"},
    {"name": "CNN Indo Ekon", "url": "https://www.cnnindonesia.com/ekonomi", "selector": "article h2"},
    {"name": "Tempo Bisnis", "url": "https://bisnis.tempo.co/", "selector": "h2.title a"},
    {"name": "Sindonews Ekbis", "url": "https://ekbis.sindonews.com/", "selector": ".breaking-title a"},
    {"name": "Liputan6 Saham", "url": "https://www.liputan6.com/saham", "selector": ".articles--iridescent-list--text-item__title-link"},
    {"name": "Suara Bisnis", "url": "https://www.suara.com/bisnis", "selector": ".text-link h3"},
    {"name": "Tribun Bisnis", "url": "https://www.tribunnews.com/bisnis", "selector": ".f16 a"},
    {"name": "Antara Bisnis", "url": "https://www.antaranews.com/ekonomi", "selector": ".post-title a"},
    {"name": "Republika Ekon", "url": "https://ekonomi.republika.co.id/", "selector": "h3 a"},
    {"name": "JawaPos Ekon", "url": "https://www.jawapos.com/ekonomi", "selector": ".latest__title a"},
    {"name": "Okezone Economy", "url": "https://economy.okezone.com/", "selector": ".title a"},
    {"name": "BeritaSatu Ekon", "url": "https://www.beritasatu.com/ekonomi", "selector": ".style_title__1d_1X"},
    {"name": "Viva Bisnis", "url": "https://www.viva.co.id/bisnis", "selector": ".title-content h3"},
    {"name": "Katadata Fin", "url": "https://katadata.co.id/finansial", "selector": ".post-title"},

    {"name": "IndoPremier", "url": "https://www.indopremier.com/ipotnews/news", "selector": ".title-news"},
    {"name": "Phillip Sekuritas", "url": "https://www.poems.co.id/", "selector": ".news-title"},
    {"name": "MNC Sekuritas", "url": "https://www.mncsekuritas.id/investor-update", "selector": "h4"},
    {"name": "Samuel Sekuritas", "url": "https://www.samuel.co.id/news-research/", "selector": ".entry-title a"},

    {"name": "Bloomberg", "url": "https://www.bloomberg.com/markets", "selector": "h3"},
    {"name": "Reuters Market", "url": "https://www.reuters.com/markets/", "selector": "h3 a"},
    {"name": "Yahoo Finance", "url": "https://finance.yahoo.com/topic/stock-market-news/", "selector": "h3"},
    {"name": "Investing.com", "url": "https://www.investing.com/news/stock-market-news", "selector": ".text-xl"},
    {"name": "MarketWatch", "url": "https://www.marketwatch.com/latest-news", "selector": ".article__headline a"},
    {"name": "WSJ Markets", "url": "https://www.wsj.com/news/markets", "selector": "h3"},
    {"name": "FT Markets", "url": "https://www.ft.com/markets", "selector": ".js-teaser-heading-link"},
    {"name": "Nikkei Asia", "url": "https://asia.nikkei.com/Business/Markets", "selector": "h3 a"},
    {"name": "CNA Business", "url": "https://www.channelnewsasia.com/business", "selector": "h6 a"},
    {"name": "TechCrunch Fin", "url": "https://techcrunch.com/category/finance/", "selector": "h2 a"},
    {"name": "CoinDesk", "url": "https://www.coindesk.com/", "selector": "h6"},
    {"name": "CoinTelegraph", "url": "https://cointelegraph.com/", "selector": ".post-card__title"},
    {"name": "TheStreet", "url": "https://www.thestreet.com/markets", "selector": "h2"},
    {"name": "BusinessInsider", "url": "https://www.businessinsider.com/markets", "selector": "a.tout-title-link"},
    {"name": "Forbes Money", "url": "https://www.forbes.com/money/", "selector": "h3"},
]

seen_links = set()

def is_market_relevant(title):
    title_lower = title.lower()
    
    for bad in BLACKLIST:
        if bad in title_lower:
            return False

    has_keyword = any(k in title_lower for k in KEYWORDS_MARKET)
    
    has_ticker = bool(re.search(r'\b[A-Z]{4}\b', title))
    
    return has_keyword or has_ticker

def save_to_csv(data):
    file_exists = os.path.isfile(CSV_FILENAME)
    try:
        with open(CSV_FILENAME, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(['Timestamp', 'Source', 'Title', 'Link', 'Content'])
            writer.writerow(data)
    except Exception as e:
        print(f"[CSV ERROR] {e}")

async def get_article_content(page, url):
    """Fungsi untuk masuk ke link dan ambil isi berita"""
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=15000)
        
        paragraphs = await page.locator("p").all_inner_texts()
        
        valid_paragraphs = [p.strip() for p in paragraphs if len(p.strip()) > 50]
        
        full_text = " ".join(valid_paragraphs)

        return full_text[:1000]
    except:
        return ""

async def fetch_site(context, source, sem):
    async with sem:
        page = await context.new_page()
        try:
            await page.set_extra_http_headers({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"})
            
            await page.goto(source["url"], wait_until="domcontentloaded", timeout=25000)
            
            elements = await page.locator(source["selector"]).all()
            
            #  20 berita per situs per putaran
            for element in elements[:20]:
                try:
                    title = await element.inner_text()
                    clean_title = title.strip()
                    
                    if len(clean_title) > 15 and is_market_relevant(clean_title):
                        
                        link = ""
                        tag_name = await element.evaluate("el => el.tagName")
                        
                        if tag_name == "A":
                            link = await element.get_attribute("href")
                        else:
                            link_element = element.locator("a").first
                            if await link_element.count() > 0:
                                link = await link_element.get_attribute("href")
                        
                        if link and link not in seen_links:
                            if not link.startswith("http"):
                                base_url = "/".join(source["url"].split("/")[:3]) 
                                link = base_url + ("/" if not link.startswith("/") else "") + link

                            print(f"   > Mengambil isi berita: {clean_title[:40]}...")
                            
                            content = await get_article_content(page, link)
                            
                            if content:
                                timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                                print(f"[{timestamp}] [SAVED] {clean_title}")
                                
                                save_to_csv([timestamp, source['name'], clean_title, link, content])
                                seen_links.add(link)
                            
                            await page.go_back(wait_until="domcontentloaded")
                            
                except Exception as e:
                    continue

        except Exception:
            pass
        finally:
            await page.close()

async def runner():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width":1280, "height":720})
        sem = asyncio.Semaphore(5)
        
        print(f"[{datetime.now().strftime('%H:%M:%S')}] ENGINE START: FULL CONTENT SCRAPING...")
        print("Mode: Mengambil Judul + Isi Berita untuk 50 Sumber.")
        print("-" * 60)

        while True:
            tasks = [fetch_site(context, src, sem) for src in SOURCES]
            await asyncio.gather(*tasks)
            
            print(f"\n... Siklus selesai. Istirahat 3 menit ...\n")
            await asyncio.sleep(180)

        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(runner())
    except KeyboardInterrupt:
        print("Sistem berhenti.")