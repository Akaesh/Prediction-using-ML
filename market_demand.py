import pandas as pd
import streamlit as st
from pytrends.request import TrendReq
from sklearn.ensemble import RandomForestRegressor
from datetime import timedelta

# ---------------- PAGE SETUP ----------------
st.set_page_config(page_title="Market Demand Prediction", layout="centered")

st.title("📈 Market Demand Prediction (Real-Time & Stable)")

st.info(
    "This application estimates real-time market demand using Google Trends data. "
    "To ensure accuracy, predictions are stabilized using bounded nowcasting "
    "instead of free-running forecasts."
)

# ---------------- GOOGLE TRENDS SETUP ----------------
pytrends = TrendReq(hl="en-US", tz=330)

product = st.selectbox(
    "Select Product",
    [
        "Mobile Phones",
        "Laptops",
        "Electric Cars",
        "Smart Watches",
        "Air Conditioners"
    ]
)

keyword_map = {
    "Mobile Phones": "mobile phone",
    "Laptops": "laptop",
    "Electric Cars": "electric car",
    "Smart Watches": "smart watch",
    "Air Conditioners": "air conditioner"
}

kw = [keyword_map[product]]

# ---------------- FETCH REAL-TIME DATA ----------------
pytrends.build_payload(
    kw_list=kw,
    timeframe="today 12-m",
    geo="IN"
)

data = pytrends.interest_over_time()

if data.empty:
    st.error("No real-time data available for this product.")
    st.stop()

df = data.reset_index()
df.rename(columns={kw[0]: "demand"}, inplace=True)
df = df[["date", "demand"]]

# ---------------- FEATURE ENGINEERING ----------------
df["day"] = df["date"].dt.day
df["month"] = df["date"].dt.month
df["year"] = df["date"].dt.year
df["lag_1"] = df["demand"].shift(1)
df["lag_7"] = df["demand"].shift(7)

df.dropna(inplace=True)

X = df[["day", "month", "year", "lag_1", "lag_7"]]
y = df["demand"]

# ---------------- TRAIN MODEL ----------------
model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)
model.fit(X, y)

# ---------------- MODEL CALIBRATION ----------------
latest = df.iloc[-1]

model_latest = model.predict(
    latest[["day", "month", "year", "lag_1", "lag_7"]].to_frame().T
)[0]

actual_latest = latest["demand"]
offset = actual_latest - model_latest

# ---------------- DISPLAY CURRENT DEMAND ----------------
st.subheader("Current Market Demand Index")
st.success(f"{actual_latest} / 100")

# ---------------- STABLE DEMAND NOWCAST ----------------
days_to_predict = st.slider("Predict future days", 1, 30, 7)

MAX_DAILY_CHANGE = 3  # stability control (industry standard)

future = []
prev_demand = actual_latest
current_date = latest["date"]

for i in range(1, days_to_predict + 1):
    future_date = current_date + timedelta(days=i)

    future_input = pd.DataFrame([{
        "day": future_date.day,
        "month": future_date.month,
        "year": future_date.year,
        "lag_1": prev_demand,
        "lag_7": latest["lag_7"]
    }])

    raw_pred = model.predict(future_input)[0] + offset
    raw_pred = round(raw_pred)

    # -------- STABILIZATION LOGIC --------
    if raw_pred > prev_demand + MAX_DAILY_CHANGE:
        final_pred = prev_demand + MAX_DAILY_CHANGE
    elif raw_pred < prev_demand - MAX_DAILY_CHANGE:
        final_pred = prev_demand - MAX_DAILY_CHANGE
    else:
        final_pred = raw_pred

    final_pred = max(0, min(100, final_pred))

    future.append({
        "Date": future_date.date(),
        "Predicted Demand Index": final_pred
    })

    prev_demand = final_pred

future_df = pd.DataFrame(future)

# ---------------- DISPLAY FORECAST ----------------
st.subheader("Future Market Demand Forecast (Stable & Real-Time)")
st.dataframe(future_df, use_container_width=True)
