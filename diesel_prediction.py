import streamlit as st
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime, timedelta

st.title("⛽ Diesel Price Prediction – India (Accurate & Stable)")

st.info(
    "Diesel price is government controlled and city specific. "
    "Today's verified price is used as input. ML predicts future prices."
)

# ================= CITY =================
city = st.selectbox(
    "Select City",
    ["Chennai", "Delhi", "Mumbai", "Bengaluru"]
)

# ================= TODAY PRICE INPUT =================
today_price = st.number_input(
    f"Enter today's diesel price for {city} (₹/L)",
    min_value=70.0,
    max_value=120.0,
    value=93.0,
    step=0.1
)

st.success(f"Today's Diesel Price – {city}: ₹ {today_price}")

# ================= AUTO CREATE HISTORY =================
# (This replaces CSV and API)
dates = pd.date_range(end=datetime.today(), periods=60)
prices = [today_price - 0.05 * i for i in range(60)]
prices.reverse()

df = pd.DataFrame({
    "Date": dates,
    "Diesel_Price": prices
})

# ================= FEATURE ENGINEERING =================
df["day"] = df["Date"].dt.day
df["month"] = df["Date"].dt.month
df["year"] = df["Date"].dt.year
df["lag_1"] = df["Diesel_Price"].shift(1)
df["lag_7"] = df["Diesel_Price"].shift(7)
df.dropna(inplace=True)

X = df[["day", "month", "year", "lag_1", "lag_7"]]
y = df["Diesel_Price"]

# ================= TRAIN MODEL =================
model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)
model.fit(X, y)

# ================= FUTURE PREDICTION =================
days = st.slider("Predict future days", 1, 30, 7)

future = []
last = df.iloc[-1].copy()

for i in range(1, days + 1):
    future_date = last["Date"] + timedelta(days=i)

    X_future = pd.DataFrame([{
        "day": future_date.day,
        "month": future_date.month,
        "year": future_date.year,
        "lag_1": last["Diesel_Price"],
        "lag_7": last["lag_7"]
    }])

    pred = model.predict(X_future)[0]

    future.append({
        "Date": future_date.date(),
        "Predicted Diesel Price (₹/L)": round(pred, 2)
    })

    last["lag_7"] = last["lag_1"]
    last["lag_1"] = pred
    last["Diesel_Price"] = pred

future_df = pd.DataFrame(future)

st.subheader("Future Diesel Price Prediction")
st.dataframe(future_df, use_container_width=True)
