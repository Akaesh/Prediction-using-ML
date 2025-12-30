import streamlit as st
import pandas as pd
from entsoe.entsoe import EntsoePandasClient
from sklearn.ensemble import RandomForestRegressor
from datetime import timedelta
import pytz

st.title("⚡ Power Load Forecasting (Near Real-Time, Official Data)")

st.info(
    "This application uses the official ENTSO-E Transparency API. "
    "Data is updated with a short operational delay (15–60 minutes)."
)

# ---------------- ENTSO-E CLIENT ----------------
API_KEY = "sk-74af74334dd7466e8fa2d4aa2c8d41e7"
client = EntsoePandasClient(api_key=API_KEY)

# Germany bidding zone
COUNTRY_CODE = "DE_LU"
tz = pytz.timezone("Europe/Berlin")

# ---------------- FETCH REAL-TIME LOAD ----------------
end = pd.Timestamp.now(tz=tz)
start = end - pd.Timedelta(days=7)  # last 7 days (short-term)

try:
    load = client.query_load(
        COUNTRY_CODE,
        start=start,
        end=end
    )
except Exception as e:
    st.error("Failed to fetch real-time load data. Check API key.")
    st.stop()

df = load.reset_index()
df.columns = ["time", "load_mw"]

# ---------------- FEATURE ENGINEERING ----------------
df["hour"] = df["time"].dt.hour
df["dayofweek"] = df["time"].dt.dayofweek
df["lag_1"] = df["load_mw"].shift(1)
df["lag_24"] = df["load_mw"].shift(24)
df.dropna(inplace=True)

X = df[["hour", "dayofweek", "lag_1", "lag_24"]]
y = df["load_mw"]

# ---------------- TRAIN MODEL ----------------
model = RandomForestRegressor(
    n_estimators=300,
    random_state=42,
    n_jobs=-1
)
model.fit(X, y)

# ---------------- SHOW CURRENT LOAD ----------------
latest = df.iloc[-1]

st.subheader("Latest Available Power Load (Official ENTSO-E)")
st.success(
    f"Time: {latest['time']} | Load: {round(latest['load_mw'], 2)} MW"
)

# ---------------- FORECAST NEXT 24 HOURS ----------------
future = []

last_time = latest["time"]
lag_1 = latest["load_mw"]
lag_24 = df.iloc[-24]["load_mw"]

for i in range(1, 25):
    future_time = last_time + timedelta(hours=i)

    X_future = pd.DataFrame([{
        "hour": future_time.hour,
        "dayofweek": future_time.dayofweek,
        "lag_1": lag_1,
        "lag_24": lag_24
    }])

    pred = model.predict(X_future)[0]

    future.append({
        "Time": future_time,
        "Predicted Load (MW)": round(pred, 2)
    })

    lag_24 = lag_1
    lag_1 = pred

future_df = pd.DataFrame(future)

st.subheader("Next 24 Hours Power Load Forecast")
st.dataframe(future_df, use_container_width=True)
