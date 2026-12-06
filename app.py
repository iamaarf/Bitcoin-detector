import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt

st.set_page_config(page_title="Live Market & Profit Terminal", page_icon="📈", layout="centered")

# --- ऊपर की पट्टी: Dark Mode टॉगल और Share बटन ---
top_col1, top_col2 = st.columns([3, 1])
with top_col1:
    st.title("📈 Live Indian Stock & Crypto Terminal")
with top_col2:
    st.write("")
    dark_mode = st.toggle("🌙 Dark Mode", value=False)

# Dark Mode और Clean UI के लिए कस्टम CSS
if dark_mode:
    st.markdown("""
        <style>
        .stApp { background-color: #0E1117; color: #FAFAFA; }
        [data-testid="stMetricValue"], [data-testid="stMetricLabel"] { color: #FAFAFA !important; }
        #MainMenu, footer {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
        <style>
        #MainMenu, footer {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)

# --- सीधे स्क्रीन पर मार्केट और कंपनी चुनने के कंट्रोल ---
st.markdown("### 🔍 अपना मार्केट और कंपनी चुनें")
c_market, c_asset, c_time = st.columns([1.2, 1.5, 1])

with c_market:
    market_type = st.selectbox("मार्केट:", ["🇮🇳 भारतीय शेयर (NSE)", "🪙 क्रिप्टो (Crypto)"])

if market_type == "🇮🇳 भारतीय शेयर (NSE)":
    assets = {
        "Reliance Industries": "RELIANCE.NS",
        "TCS": "TCS.NS",
        "Tata Motors": "TATAMOTORS.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Infosys": "INFY.NS",
        "SBI": "SBIN.NS"
    }
    time_options = ["5d", "1mo", "6mo", "1y"]
else:
    assets = {
        "Bitcoin (BTC)": "BTC-INR",
        "Ethereum (ETH)": "ETH-INR",
        "Dogecoin (DOGE)": "DOGE-INR"
    }
    time_options = ["1d", "5d", "1mo"]

with c_asset:
    selected_name = st.selectbox("कंपनी / कॉइन:", list(assets.keys()))

with c_time:
    period_choice = st.selectbox("अवधि (Time):", time_options, index=0)

ticker_symbol = assets[selected_name]
if period_choice == "1d":
    interval_choice = "1m"
elif period_choice == "5d":
    interval_choice = "15m"
else:
    interval_choice = "1d"

# रिफ्रेश और शेयर बार
btn_col1, btn_col2 = st.columns([1, 2])
with btn_col1:
    if st.button("🔄 लाइव डेटा सिंक करें"):
        st.rerun()
with btn_col2:
    with st.expander("🔗 इस ऐप को शेयर करें (Share Link)"):
        st.code("https://streamlit.app", language="text")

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

    # --- स्मूथ इंटरैक्टिव चार्ट (Ball Point & Tooltip के साथ) ---
    line_color = "#00C805" if change_val >= 0 else "#FF4B4B"
    fill_rgba = "rgba(0, 200, 5, 0.25)" if change_val >= 0 else "rgba(255, 75, 75, 0.25)"

    nearest = alt.selection_point(nearest=True, on="mouseover", fields=["Time"], empty=False)

    line = alt.Chart(df).mark_area(
        line={"color": line_color, "width": 2.5},
        interpolate="monotone",
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color=fill_rgba, offset=0),
                alt.GradientStop(color="rgba(255, 255, 255, 0.0)", offset=1),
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

    points = line.mark_point(color=line_color, fill="white", size=120, strokeWidth=3).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    )

    rules = alt.Chart(df).mark_rule(color="gray", strokeDash=[4, 4]).encode(x="Time:T").transform_filter(nearest)

    final_chart = alt.layer(line, selectors, points, rules).properties(height=360)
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
    st.warning("डेटा लोड नहीं हो पाया, कृपया थोड़ा इंतजार करें या रिफ्रेश दबाएं।")
