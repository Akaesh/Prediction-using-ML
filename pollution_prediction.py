import requests
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime, timedelta

st.title("Chennai PM2.5 – Today & Next 24 Hours Prediction")

# ---------- FETCH REAL-TIME DATA ----------
url = (
    "https://air-quality-api.open-meteo.com/v1/air-quality"
    "?latitude=13.0827&longitude=80.2707"
    "&hourly=pm2_5"
)

data = requests.get(url).json()

df = pd.DataFrame({
    "time": pd.to_datetime(data["hourly"]["time"]),
    "pm25": data["hourly"]["pm2_5"]
})

df = df.dropna()

# ---------- KEEP ONLY RECENT DATA (LAST 72 HOURS) ----------
now = datetime.utcnow()
df = df[df["time"] >= now - timedelta(hours=72)]
df = df.reset_index(drop=True)

# ---------- FEATURE ENGINEERING ----------
df["hour"] = df["time"].dt.hour
df["day"] = df["time"].dt.day
df["lag_1"] = df["pm25"].shift(1)
df["lag_3"] = df["pm25"].shift(3)
df["lag_6"] = df["pm25"].shift(6)

df = df.dropna().reset_index(drop=True)

X = df[["hour", "day", "lag_1", "lag_3", "lag_6"]]
y = df["pm25"]

# ---------- TRAIN MODEL ----------
model = RandomForestRegressor(
    n_estimators=200,
    random_state=42
)
model.fit(X, y)

# ---------- SHOW TODAY'S REAL DATA ----------
today = now.date()
today_df = df[df["time"].dt.date == today][["time", "pm25"]]

st.subheader("Today’s Real-Time Chennai PM2.5 Data")
st.dataframe(today_df)

# ---------- FUTURE PREDICTION (NEXT 24 HOURS FROM NOW) ----------
future = []

last = df.iloc[-1]
lag_1 = last["pm25"]
lag_3 = last["lag_3"]
lag_6 = last["lag_6"]

for i in range(1, 25):
    future_time = now + timedelta(hours=i)

    future_input = pd.DataFrame([{
        "hour": future_time.hour,
        "day": future_time.day,
        "lag_1": lag_1,
        "lag_3": lag_3,
        "lag_6": lag_6
    }])

    pred = model.predict(future_input)[0]

    future.append({
        "Time": future_time,
        "Predicted_PM25": round(pred, 2)
    })

    lag_6 = lag_3
    lag_3 = lag_1
    lag_1 = pred

future_df = pd.DataFrame(future)

st.subheader("Next 24 Hours PM2.5 Prediction (From Now)")
st.dataframe(future_df)
