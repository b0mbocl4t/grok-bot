
import streamlit as st
import pandas as pd
import random
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Grok Bot Simulator",
    page_icon="🤖",
    layout="wide"
)

st_autorefresh(interval=5000, key="refresh")

if "coins" not in st.session_state:
    st.session_state.coins = {
        "FIZZLE": 1.00,
        "QUOKKO": 0.50,
        "SQUISH": 2.00,
        "MOONCAT": 0.25,
        "PEPEX": 1.50
    }
    st.session_state.balance = 100.0
    st.session_state.history = [100.0]
    st.session_state.trades = 0

# Simulazione di prezzi inventati
for coin in st.session_state.coins:
    change = random.uniform(-0.025, 0.025)
    st.session_state.coins[coin] *= (1 + change)

# Scanner didattico
signals = []
for coin, price in st.session_state.coins.items():
    if random.random() > 0.5:
        signals.append({
            "Coin": coin,
            "Prezzo simulato": round(price, 4),
            "Segnale": "WATCH"
        })

st.session_state.history.append(st.session_state.balance)

st.title("🤖 GROK BOT")
st.caption("SIMULATION MODE • NO REAL TRADING")

a, b, c = st.columns(3)

a.metric("Virtual balance", f"${st.session_state.balance:.2f}")
b.metric("Trades simulati", st.session_state.trades)
c.metric("Coins monitorate", len(st.session_state.coins))

st.divider()

left, right = st.columns([2, 1])

with left:
    st.subheader("📈 Balance history")
    st.line_chart(st.session_state.history)

with right:
    st.subheader("🔎 Automatic scanner")
    st.dataframe(
        pd.DataFrame(signals),
        use_container_width=True
    )

st.divider()

st.subheader("🪙 Monitored coins")

data = [
    {"Coin": coin, "Price": round(price, 5)}
    for coin, price in st.session_state.coins.items()
]

st.dataframe(pd.DataFrame(data), use_container_width=True)

st.info(
    "Educational demo: all prices are randomly generated. "
    "No real cryptocurrency data or transactions are used."
)
