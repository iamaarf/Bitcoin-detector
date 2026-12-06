import streamlit as st
import pandas as pd
import yfinance as yf
import altair as alt

st.set_page_config(page_title="Pro Live Crypto Tracker", page_icon="🪙")
st.title("🪙 Pro Live Crypto Tracker (1-Min Real-Time)")

coin = st.sidebar.selectbox("अपना कॉइन चुनें:", ["BTC-INR (Bitcoin)", "ETH-INR (Ethereum)", "DOGE-INR (Dogecoin)"])
ticker_symbol = coin.split(" ")[0]

# रिफ्रेश बटन ताकि आप एक क्लिक में सबसे ताजा सेकंड की कीमत देख सकें
if st.button("🔄 अभी रिफ्रेश करें (Live Sync)"):
    st.rerun()

# 1 मिनट के अंतराल (1m interval) का सबसे तेज डेटा
data = yf.download(ticker_symbol, period="1d", interval="1m", progress=False)

if not data.empty:
    df = data[["Close"]].reset_index()
    df.columns = ["Time", "Price"]
    if isinstance(df["Price"], pd.DataFrame):
        df["Price"] = df["Price"].iloc[:, 0]

    latest_price = float(df["Price"].iloc[-1])
    start_price = float(df["Price"].iloc[0])
    change_val = latest_price - start_price
    change_pct = round((change_val / start_price) * 100, 2)

    st.metric(
        label=f"{ticker_symbol} की ताजा कीमत (1-Min Live)",
        value=f"₹ {latest_price:,.2f}",
        delta=f"₹ {change_val:,.2f} ({change_pct}% आज)"
    )

    # Google Finance जैसा ज़ूम किया हुआ सुंदर ग्राफ (Altair Chart)
    chart = alt.Chart(df).mark_line(color="#00C805", strokeWidth=2).encode(
        x=alt.X("Time:T", title="समय (Time)"),
        y=alt.Y("Price:Q", scale=alt.Scale(zero=False), title="कीमत (INR)"),
        tooltip=["Time:T", "Price:Q"]
    ).properties(height=350)

    st.altair_chart(chart, use_container_width=True)
# ऊपर के सारे एडमिन/शेयर आइकन छुपाने के लिए
st.markdown("""
    <style>
    header {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)
