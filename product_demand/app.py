import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor

st.title("US Retail Sales – Upcoming Months Prediction")

df = pd.read_csv(r"D:\downlodes\RSAFS.csv", skiprows=1)
df.columns = ["DATE", "SALES"]

df["DATE"] = pd.to_datetime(df["DATE"])
df = df.sort_values("DATE").reset_index(drop=True)

df["MONTH"] = df["DATE"].dt.month
df["YEAR"] = df["DATE"].dt.year
df["LAG_1"] = df["SALES"].shift(1)
df["LAG_12"] = df["SALES"].shift(12)

df = df.dropna().reset_index(drop=True)

X = df[["MONTH", "YEAR", "LAG_1", "LAG_12"]]
y = df["SALES"]

model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)
model.fit(X, y)

last = df.iloc[-1].copy()

months_to_predict = st.slider(
    "Select number of upcoming months to predict",
    min_value=1,
    max_value=12,
    value=6
)

future_results = []

current_month = last["MONTH"]
current_year = last["YEAR"]
lag_1 = last["SALES"]
lag_12 = last["LAG_1"]

for _ in range(months_to_predict):
    current_month += 1
    if current_month > 12:
        current_month = 1
        current_year += 1

    future_input = pd.DataFrame([{
        "MONTH": current_month,
        "YEAR": current_year,
        "LAG_1": lag_1,
        "LAG_12": lag_12
    }])

    future_sales = model.predict(future_input)[0]

    future_results.append({
        "YEAR": current_year,
        "MONTH": current_month,
        "PREDICTED_SALES": round(future_sales, 2)
    })

    lag_12 = lag_1
    lag_1 = future_sales

future_df = pd.DataFrame(future_results)

st.subheader("Latest Historical Data Used")
st.dataframe(df.tail())

st.subheader("Upcoming Months Sales Prediction")
st.dataframe(future_df)
