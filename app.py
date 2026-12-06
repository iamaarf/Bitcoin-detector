from streamlit_autorefresh import st_autorefresh

# हर 60 सेकंड (60,000 मिलीसेकंड) में अपने आप लाइव डेटा अपडेट करेगा
st_autorefresh(interval=10000, key="crypto_live_refresh")

import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt

st.set_page_config(page_title="Pro Live Crypto Tracker", page_icon="🪙", layout="centered")

# ऊपर के एडमिन/शेयर आइकन छुपाने के लिए (ताकि वेबसाइट एकदम असली दिखे)
st.markdown("""
    <style>
    header {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

st.title("🪙 Pro Live Crypto Tracker (1-Min Real-Time)")

coin = st.sidebar.selectbox("अपना कॉइन चुनें:", ["BTC-INR (Bitcoin)", "ETH-INR (Ethereum)", "DOGE-INR (Dogecoin)"])
ticker_symbol = coin.split(" ")[0]

if st.button("🔄 अभी रिफ्रेश करें (Live Sync)"):
    st.rerun()

# 1 मिनट का इंट्राडे लाइव डेटा
data = yf.download(ticker_symbol, period="1d", interval="1m", progress=False)

if not data.empty:
    df = data[["Close"]].reset_index()
    df.columns = ["Time", "Price"]
    if isinstance(df["Price"], pd.DataFrame):
        df["Price"] = df["Price"].iloc[:, 0]

    # समय को भारतीय समय (IST) में बदलना और सुंदर फॉर्मेट देना
    if df["Time"].dt.tz is None:
        df["Time"] = df["Time"].dt.tz_localize("UTC").dt.tz_convert("Asia/Kolkata")
    else:
        df["Time"] = df["Time"].dt.tz_convert("Asia/Kolkata")
    
    df["Formatted_Price"] = df["Price"].apply(lambda x: f"₹ {x:,.2f}")
    df["Formatted_Time"] = df["Time"].dt.strftime("%I:%M %p IST")

    latest_price = float(df["Price"].iloc[-1])
    start_price = float(df["Price"].iloc[0])
    change_val = latest_price - start_price
    change_pct = round((change_val / start_price) * 100, 2)

    st.metric(
        label=f"{ticker_symbol} की ताजा कीमत (1-Min Live)",
        value=f"₹ {latest_price:,.2f}",
        delta=f"₹ {change_val:,.2f} ({change_pct}% आज)"
    )

    # --- माउस ले जाने पर Ball Point और Tooltip दिखाने वाला स्मूथ चार्ट ---
    nearest = alt.selection_point(
        nearest=True, on="mouseover", fields=["Time"], empty=False
    )

    # 1. मुख्य स्मूथ हरी लाइन (Smooth Line) + हल्की हरी परछाई (Area Gradient)
    line = alt.Chart(df).mark_area(
        line={"color": "#00C805", "width": 2.5},
        interpolate="monotone",
        color=alt.Gradient(
            gradient="linear",
            stops=[
                alt.GradientStop(color="rgba(0, 200, 5, 0.25)", offset=0),
                alt.GradientStop(color="rgba(0, 200, 5, 0.0)", offset=1),
            ],
            x1=1, x2=1, y1=1, y2=0
        )
    ).encode(
        x=alt.X("Time:T", title="समय (IST)"),
        y=alt.Y("Price:Q", scale=alt.Scale(zero=False), title="कीमत (INR)")
    )

    # 2. माउस की पोजीशन पकड़ने के लिए अदृश्य लेयर
    selectors = alt.Chart(df).mark_point().encode(
        x="Time:T",
        opacity=alt.value(0),
        tooltip=[
            alt.Tooltip("Formatted_Time:N", title="🕒 समय"),
            alt.Tooltip("Formatted_Price:N", title="💰 कीमत")
        ]
    ).add_params(nearest)

    # 3. हरी लाइन पर चमकने वाला बड़ा Ball Point
    points = line.mark_point(
        color="#00C805", fill="white", size=120, strokeWidth=3
    ).encode(
        opacity=alt.condition(nearest, alt.value(1), alt.value(0))
    )

    # 4. कर्सर के साथ चलने वाली खड़ी गाइड लाइन (Vertical Crosshair)
    rules = alt.Chart(df).mark_rule(color="gray", strokeDash=[4, 4]).encode(
        x="Time:T"
    ).transform_filter(nearest)

    # चारों लेयर्स को एक साथ जोड़ना
    final_chart = alt.layer(line, selectors, points, rules).properties(height=380)

    st.altair_chart(final_chart, use_container_width=True)
