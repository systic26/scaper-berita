import streamlit as st
import pandas as pd
import plotly.express as px
import time
import os

st.set_page_config(page_title="Market Intel", page_icon="📈", layout="wide")

POS_WORDS = ["naik", "menguat", "laba", "untung", "cuan", "dividen", "bullish", "hijau", "rebound", "ara", "positif", "tumbuh", "rekor", "buy", "akumulasi", "meroket"]
NEG_WORDS = ["turun", "melemah", "rugi", "anjlok", "boncos", "bearish", "merah", "koreksi", "arb", "negatif", "bangkrut", "utang", "suspend", "sell", "cut loss", "longsor"]

def get_sentiment(text):
    if not isinstance(text, str): return "Netral"
    text = text.lower()
    score = 0
    for word in POS_WORDS:
        if word in text: score += 1
    for word in NEG_WORDS:
        if word in text: score -= 1
    
    if score > 0: return "Positif"
    elif score < 0: return "Negatif"
    else: return "Netral"

def load_data():
    if not os.path.exists("market_data_live.csv"):
        return pd.DataFrame(columns=["Timestamp", "Source", "Title", "Status", "Sentiment"])
    try:
        df = pd.read_csv("market_data_live.csv")
        df['Sentiment'] = df['Title'].apply(get_sentiment)
        return df
    except:
        return pd.DataFrame()

st.title("🇮🇩 Real-time Market Intelligence")

if st.button('🔄 Update Data'):
    st.rerun()

df = load_data()

if df.empty:
    st.info("⏳ Menunggu data masuk... Pastikan scraper.py sedang berjalan!")
else:
    col1, col2, col3, col4 = st.columns(4)
    
    pos = len(df[df['Sentiment'] == 'Positif'])
    neg = len(df[df['Sentiment'] == 'Negatif'])
    total = len(df)
    
    mood = "SIDEWAYS 🦀"
    if pos > neg: mood = "BULLISH 🐂"
    elif neg > pos: mood = "BEARISH 🐻"

    col1.metric("Total Berita", total)
    col2.metric("Market Mood", mood)
    col3.metric("Positif", pos)
    col4.metric("Negatif", neg)

    st.markdown("---")

    c1, c2 = st.columns([1, 2])
    
    with c1:
        st.subheader("Sentimen Meter")
        fig = px.pie(df, names='Sentiment', color='Sentiment', 
                     color_discrete_map={'Positif':'#00CC96', 'Negatif':'#EF553B', 'Netral':'#636EFA'},
                     hole=0.6)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.subheader("Aktivitas Sumber Berita")
        src_counts = df['Source'].value_counts().reset_index()
        src_counts.columns = ['Source', 'Count']
        fig_bar = px.bar(src_counts.head(10), x='Count', y='Source', orientation='h', color='Count')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("📰 Live Feed (Terbaru)")
    st.dataframe(df[['Timestamp', 'Source', 'Sentiment', 'Title']].iloc[::-1], use_container_width=True, hide_index=True)