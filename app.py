
import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from streamlit_autorefresh import st_autorefresh

# CONFIG
st.set_page_config(
    page_title="GROK BOT",
    page_icon="🤖",
    layout="wide"
)

st_autorefresh(interval=60000, key="refresh")

API = "https://api.dexscreener.com"

# STYLE
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: radial-gradient(ellipse at 50% 0%, #17112d 0%, #090b12 48%, #08090e 100%);
    color: #f1f3fa;
    font-family: 'Inter', sans-serif;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #f5f5ff !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(135deg,#171b2a,#10131e);
    border: 1px solid #292c40;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 0 20px #7355ff12;
    transition: 0.3s;
}

[data-testid="stMetric"]:hover {
    border-color: #9274ff;
    box-shadow: 0 0 22px #795cff35;
    transform: translateY(-3px);
}

.live-dot {
    display: inline-block;
    width: 9px;
    height: 9px;
    background: #35edaa;
    border-radius: 50%;
    margin-right: 8px;
    animation: pulse 1.5s infinite;
}

@keyframes pulse {
    0% { box-shadow: 0 0 0 0 #35edaa99; }
    70% { box-shadow: 0 0 0 9px #35edaa00; }
    100% { box-shadow: 0 0 0 0 #35edaa00; }
}

.hero {
    background: linear-gradient(110deg,#19152f,#121827,#10232a);
    border: 1px solid #383052;
    border-radius: 20px;
    padding: 25px;
    margin-bottom: 25px;
    box-shadow: 0 0 35px #765aff15;
}

.hero-title {
    font-size: 34px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-sub {
    color: #9da3bd;
    font-size: 13px;
}

.section {
    background: #11141f;
    border: 1px solid #272b3c;
    border-radius: 15px;
    padding: 20px;
    margin-top: 15px;
}

div.stButton > button {
    background: linear-gradient(90deg,#7756ff,#9a63ff);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

div.stButton > button:hover {
    box-shadow: 0 0 20px #805cff88;
    border: none;
}

[data-testid="stDataFrame"] {
    border: 1px solid #292d40;
    border-radius: 12px;
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# API DATA
@st.cache_data(ttl=60)
def get_tokens():

    try:
        profiles = requests.get(
            f"{API}/token-profiles/latest/v1",
            timeout=15
        ).json()

        boosts = requests.get(
            f"{API}/token-boosts/latest/v1",
            timeout=15
        ).json()

        if not isinstance(profiles, list):
            profiles = []

        if not isinstance(boosts, list):
            boosts = []

        tokens = {}

        for item in profiles + boosts:
            chain = item.get("chainId")
            address = item.get("tokenAddress")

            if chain and address:
                key = (chain, address)

                if key not in tokens:
                    tokens[key] = {
                        "chain": chain,
                        "address": address,
                        "boosted": False
                    }

                if item in boosts:
                    tokens[key]["boosted"] = True

        results = []

        # Limit the number of requests
        chains = {}

        for token in list(tokens.values())[:60]:
            chains.setdefault(token["chain"], []).append(token)

        for chain, items in chains.items():

            addresses = [
                x["address"] for x in items[:30]
            ]

            if not addresses:
                continue

            response = requests.get(
                f"{API}/tokens/v1/{chain}/" + ",".join(addresses),
                timeout=20
            )

            response.raise_for_status()
            pairs = response.json()

            if not isinstance(pairs, list):
                continue

            for pair in pairs:

                base = pair.get("baseToken", {})
                address = base.get("address", "")

                liquidity = pair.get("liquidity") or {}
                volume = pair.get("volume") or {}
                change = pair.get("priceChange") or {}
                txns = pair.get("txns") or {}

                token_info = tokens.get((chain, address), {})

                results.append({
                    "Name": base.get("name", "Unknown"),
                    "Symbol": base.get("symbol", "?"),
                    "Chain": chain,
                    "Price": float(pair.get("priceUsd") or 0),
                    "Market Cap": pair.get("marketCap") or pair.get("fdv") or 0,
                    "Liquidity": liquidity.get("usd") or 0,
                    "Volume 24h": volume.get("h24") or 0,
                    "Change 1h %": change.get("h1") or 0,
                    "Change 24h %": change.get("h24") or 0,
                    "Buys 24h": (txns.get("h24") or {}).get("buys", 0),
                    "Sells 24h": (txns.get("h24") or {}).get("sells", 0),
                    "Boosted": token_info.get("boosted", False),
                    "URL": pair.get("url", "")
                })

        return results, None

    except Exception as e:
        return [], str(e)


# HEADER
st.markdown("""
<div class="hero">
    <div class="hero-title">🤖 GROK BOT</div>
    <div class="hero-sub">
        MEMECOIN MARKET MONITOR · DEXSCREENER DATA
    </div>
    <br>
    <span class="live-dot"></span>
    <span style="color:#35edaa;font-weight:700;">MONITORING</span>
    <span style="color:#9298ae;"> · READ ONLY · NO REAL TRADING</span>
</div>
""", unsafe_allow_html=True)


# LOAD DATA
with st.spinner("Scanning market data..."):
    tokens, error = get_tokens()

df = pd.DataFrame(tokens)

if df.empty:

    st.warning(
        "Nessun dato disponibile al momento. "
        "Riprova tra poco."
    )

    if error:
        st.caption(error)

    st.stop()


# FILTERS
st.subheader("⚙️ Scanner settings")

f1, f2, f3 = st.columns(3)

with f1:
    chain_options = ["All"] + sorted(df["Chain"].unique().tolist())
    selected_chain = st.selectbox("Blockchain", chain_options)

with f2:
    min_liquidity = st.number_input(
        "Minimum liquidity ($)",
        min_value=0,
        value=0,
        step=1000
    )

with f3:
    search = st.text_input("Search coin", placeholder="Search symbol or name...")


filtered = df.copy()

if selected_chain != "All":
    filtered = filtered[filtered["Chain"] == selected_chain]

filtered = filtered[filtered["Liquidity"] >= min_liquidity]

if search:
    filtered = filtered[
        filtered["Name"].str.contains(search, case=False, na=False)
        | filtered["Symbol"].str.contains(search, case=False, na=False)
    ]

# METRICS
st.subheader("📊 Market overview")

a, b, c, d = st.columns(4)

a.metric("Coins found", len(filtered))
b.metric("Total liquidity", f"${filtered['Liquidity'].sum():,.0f}")
c.metric("24h volume", f"${filtered['Volume 24h'].sum():,.0f}")
d.metric("Promoted profiles", int(filtered["Boosted"].sum()))

# CHARTS
st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("📈 Market movement")

chart_data = filtered.sort_values(
    "Change 24h %", ascending=False
).head(12)

if not chart_data.empty:
    fig = px.bar(
        chart_data,
        x="Symbol",
        y="Change 24h %",
        color="Change 24h %",
        color_continuous_scale=["#ff526c", "#343b58", "#39e6a3"],
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=330,
        margin=dict(l=10,r=10,t=20,b=10),
        coloraxis_showscale=False
    )

    st.plotly_chart(fig, use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)


# COIN TABLE
st.markdown('<div class="section">', unsafe_allow_html=True)
st.subheader("🔎 Live token scanner")

display = filtered.sort_values(
    "Volume 24h", ascending=False
).copy()

display["Price"] = display["Price"].map(
    lambda x: f"${x:.8f}" if x < 0.01 else f"${x:.4f}"
)

display["Market Cap"] = display["Market Cap"].map(
    lambda x: f"${x:,.0f}"
)

display["Liquidity"] = display["Liquidity"].map(
    lambda x: f"${x:,.0f}"
)

display["Volume 24h"] = display["Volume 24h"].map(
    lambda x: f"${x:,.0f}"
)

st.dataframe(
    display[
        [
            "Symbol", "Name", "Chain", "Price",
            "Market Cap", "Liquidity",
            "Volume 24h", "Change 1h %",
            "Change 24h %", "Boosted", "URL"
        ]
    ],
    use_container_width=True,
    hide_index=True,
    column_config={
        "URL": st.column_config.LinkColumn("DexScreener")
    }
)

st.markdown('</div>', unsafe_allow_html=True)

st.caption(
    "Data source: DexScreener public API · Refresh: 60 seconds. "
    "Market data can be delayed or incomplete. "
    "Boosted status indicates promotion, not quality or safety."
)
