import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt
from streamlit_autorefresh import st_autorefresh

st.set_page_config(page_title="Live Indian Stock & Crypto Terminal", page_icon="📈", layout="centered")

# --- हर 10 सेकंड में अपने आप लाइव डेटा अपडेट करेगा ---
st_autorefresh(interval=10000, key="live_market_auto_refresh")

# --- ऊपर की पट्टी: टाइटल और Dark/Light Theme Toggle ---
top_col1, top_col2 = st.columns([3, 1.2])
with top_col1:
    st.title("📈 Live Indian Stock & Crypto Terminal")
with top_col2:
    st.write("")
    dark_mode = st.toggle("🌙 Dark Mode", value=True)

# --- दोनों थीम (Dark & Light) के लिए 100% परफेक्ट और क्लियर CSS ---
if dark_mode:
    st.markdown("""
        <style>
        header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
        .stApp { background-color: #12161F !important; color: #FFFFFF !important; }
        h1, h2, h3, p, label, .stMarkdown, [data-testid="stWidgetLabel"] p { color: #FFFFFF !important; }
        
        /* Selectbox और Input की सभी परतों को Dark रखना */
        div[data-baseweb="select"] > div,
        div[data-baseweb="select"] > div > div,
        div[data-baseweb="input"] > div,
        div[data-baseweb="base-input"] {
            background-color: #1E2430 !important;
            color: #FFFFFF !important;
            border-color: #30363D !important;
        }
        div[data-baseweb="select"] *, input {
            color: #FFFFFF !important;
        }
        ul[role="listbox"], ul[role="listbox"] li {
            background-color: #1E2430 !important;
            color: #FFFFFF !important;
        }
        ul[role="listbox"] li:hover {
            background-color: #2D3545 !important;
        }
        
        /* Metric कार्ड्स और Delta बैज (Dark) */
        [data-testid="stMetricValue"] { color: #FFFFFF !important; }
        [data-testid="stMetricLabel"] p { color: #9BA3B4 !important; }
        </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <style>
        header[data-testid="stHeader"], #MainMenu, footer { display: none !important; }
        .stApp { background-color: #F8FAFC !important; color: #0F172A !important; }
        h1, h2, h3, p, label, .stMarkdown, [data-testid="stWidgetLabel"] p { color: #0F172A !important; }
        
        /* Selectbox और Input की सभी परतों को एकदम White और अक्षरों को Black रखना */
        div[data-baseweb="select"] > div,
        div[data-baseweb="select"] > div > div,
        div[data-baseweb="input"] > div,
        div[data-baseweb="base-input"] {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
            border-color: #CBD5E1 !important;
        }
        div[data-baseweb="select"] *, input {
            color: #0F172A !important;
        }
        ul[role="listbox"], ul[role="listbox"] li {
            background-color: #FFFFFF !important;
            color: #0F172A !important;
        }
        ul[role="listbox"] li:hover {
            background-color: #E2E8F0 !important;
        }
        
        /* Metric कार्ड्स और Delta बैज (Light) */
        [data-testid="stMetricValue"] { color: #0F172A !important; }
        [data-testid="stMetricLabel"] p { color: #475569 !important; }
        [data-testid="stMetricDelta"] {
            background-color: #E2E8F0 !important;
            padding: 2px 8px !important;
            border-radius: 12px !important;
        }
        </style>
    """, unsafe_allow_html=True)

# --- भारत की प्रमुख कंपनियाँ (NSE) और टॉप क्रिप्टोकरेंसी ---
INDIAN_STOCKS = {
    "Reliance Industries": "RELIANCE.NS",
    "Tata Consultancy Services (TCS)": "TCS.NS",
    "Tata Motors": "TATAMOTORS.NS",
    "Tata Steel": "TATASTEEL.NS",
    "Tata Power": "TATAPOWER.NS",
    "Titan Company (Tata)": "TITAN.NS",
    "Infosys": "INFY.NS",
    "Wipro": "WIPRO.NS",
    "HCL Technologies": "HCLTECH.NS",
    "Tech Mahindra": "TECHM.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "State Bank of India (SBI)": "SBIN.NS",
    "Axis Bank": "AXISBANK.NS",
    "Kotak Mahindra Bank": "KOTAKBANK.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "ITC Limited": "ITC.NS",
    "Hindustan Unilever (HUL)": "HINDUNILVR.NS",
    "Larsen & Toubro (L&T)": "LT.NS",
    "Maruti Suzuki": "MARUTI.NS",
    "Mahindra & Mahindra (M&M)": "M&M.NS",
    "Sun Pharma": "SUNPHARMA.NS",
    "Adani Enterprises": "ADANIENT.NS",
    "Adani Ports": "ADANIPORTS.NS",
    "NTPC": "NTPC.NS",
    "Power Grid Corp": "POWERGRID.NS",
    "Coal India": "COALINDIA.NS",
    "Asian Paints": "ASIANPAINT.NS",
    "UltraTech Cement": "ULTRACEMCO.NS",
    "Zomato (Eternal)": "ETERNAL.NS",
    "Paytm (One97)": "PAYTM.NS",
    "IRCTC": "IRCTC.NS",
    "HAL (Hindustan Aeronautics)": "HAL.NS",
    "BEL (Bharat Electronics)": "BEL.NS"
}

CRYPTO_COINS = {
    "Bitcoin (BTC)": "BTC-INR",
    "Ethereum (ETH)": "ETH-INR",
    "Solana (SOL)": "SOL-INR",
    "XRP (Ripple)": "XRP-INR",
    "BNB (Binance Coin)": "BNB-INR",
    "Dogecoin (DOGE)": "DOGE-INR",
    "Cardano (ADA)": "ADA-INR",
    "Avalanche (AVAX)": "AVAX-INR",
    "Polkadot (DOT)": "DOT-INR",
    "Polygon (POL)": "POL-INR",
    "Chainlink (LINK)": "LINK-INR",
    "Shiba Inu (SHIB)": "SHIB-INR"
}

# --- मार्केट और कंपनी चुनने के कंट्रोल ---
st.markdown("### 🔍 अपना मार्केट और कंपनी चुनें")
c_market, c_asset, c_time = st.columns([1.2, 1.8, 1])

with c_market:
    market_type = st.selectbox("मार्केट:", ["🇮🇳 भारतीय शेयर (NSE)", "🪙 क्रिप्टो (Crypto)"])

if market_type == "🇮🇳 भारतीय शेयर (NSE)":
    assets = INDIAN_STOCKS
    time_options = ["5d", "1mo", "6mo", "1y", "5y"]
else:
    assets = CRYPTO_COINS
    time_options = ["1d", "5d", "1mo", "6mo"]

with c_asset:
    selected_name = st.selectbox("कंपनी / कॉइन चुनें या लिखें:", list(assets.keys()))

with c_time:
    period_choice = st.selectbox("अवधि (Time):", time_options, index=0)

ticker_symbol = assets[selected_name]
if period_choice == "1d":
    interval_choice = "1m"
elif period_choice == "5d":
    interval_choice = "15m"
else:
    interval_choice = "1d"

st.caption("🟢 Auto-Live Sync चालू है — हर 10 सेकंड में रेट अपने आप अपडेट हो रहा है")
st.divider()

# --- लाइव डेटा खींचना ---
data = yf.download(ticker_symbol, period=period_choice, interval=interval_choice, progress=False)

if not data.empty:
    df = data[["Close"]].reset_index()
    df.columns = ["Time", "Price"]
    if isinstance(df["Price"], pd.DataFrame):
        df["Price"] = df["Price"].iloc[:, 0]

    # भारतीय समय (IST) में बदलना
    if df["Time"].dt.tz is None:
        df["Time"] = df["Time"].dt.tz_localize("UTC").dt.tz_convert("Asia/Kolkata")
    else:
        df["Time"] = df["Time"].dt.tz_convert("Asia/Kolkata")

    df["Formatted_Price"] = df["Price"].apply(lambda x: f"₹ {x:,.2f}")
    time_fmt = "%d %b, %I:%M %p" if interval_choice in ["1m", "15m"] else "%d %b %Y"
    df["Formatted_Time"] = df["Time"].dt.strftime(time_fmt)

    latest_price = float(df["Price"].iloc[-1])
    start_price = float(df["Price"].iloc[0])
    change_val = latest_price - start_price
    change_pct = round((change_val / start_price) * 100, 2)

    st.metric(
        label=f"{selected_name} ({ticker_symbol}) की ताजा कीमत",
        value=f"₹ {latest_price:,.2f}",
        delta=f"₹ {change_val:,.2f} ({change_pct}%)"
    )

    # --- स्मूथ इंटरैक्टिव चार्ट (Dark & Light दोनों में परफेक्ट) ---
    line_color = "#00C853" if change_val >= 0 else "#FF3D00"
    fill_rgba = "rgba(0, 200, 83, 0.22)" if change_val >= 0 else "rgba(255, 61, 0, 0.22)"
    chart_bg = "#12161F" if dark_mode else "#F8FAFC"
    axis_color = "#9BA3B4" if dark_mode else "#334155"
    grid_color = "#232936" if dark_mode else "#CBD5E1"

    nearest = alt.selection_point(nearest=True, on="mouseover", fields=["Time"], empty=False)

    line = alt.Chart(df).mark_area(
        line={"color": line_color, "width": 2.5},
        interpolate="monotone",
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color=fill_rgba, offset=0),
                alt.GradientStop(color="rgba(18, 22, 31, 0.0)", offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0
        )
    ).encode(
        x=alt.X("Time:T", title="समय / तारीख"),
        y=alt.Y("Price:Q", scale=alt.Scale(zero=False), title="कीमत (INR)")
    )

    selectors = alt.Chart(df).mark_point().encode(
        x="Time:T",
        opacity=alt.value(0),
        tooltip=[
            alt.Tooltip("Formatted_Time:N", title="🕒 समय"),
            alt.Tooltip("Formatted_Price:N", title="💰 कीमत")
        ]
    ).add_params(nearest)

    points = line.mark_point(color=line_color, fill=chart_bg, size=120, strokeWidth=3).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    )

    rules = alt.Chart(df).mark_rule(color="#6E7681", strokeDash=[4, 4]).encode(x="Time:T").transform_filter(nearest)

    final_chart = alt.layer(line, selectors, points, rules).properties(
        height=360,
        background=chart_bg
    ).configure_view(
        strokeWidth=0,
        fill=chart_bg
    ).configure_axis(
        labelColor=axis_color,
        titleColor=axis_color,
        gridColor=grid_color,
        domainColor=grid_color
    )

    st.altair_chart(final_chart, use_container_width=True)

    # --- लाइव Profit / Loss कैलकुलेटर ---
    st.divider()
    st.subheader("🧮 लाइव Profit / Loss कैलकुलेटर")
    invest_amount = st.number_input("निवेश की राशि डालें (₹ में):", min_value=100, max_value=10000000, value=10000, step=1000)

    units_bought = invest_amount / start_price
    current_value = units_bought * latest_price
    net_profit_loss = current_value - invest_amount

    c1, c2, c3 = st.columns(3)
    c1.metric("खरीदी गई मात्रा (Units)", f"{units_bought:.4f}")
    c2.metric("आज की कुल वैल्यू", f"₹ {current_value:,.2f}")
    c3.metric("शुद्ध लाभ / हानि (P&L)", f"₹ {net_profit_loss:,.2f}", f"{change_pct}%")
else:
