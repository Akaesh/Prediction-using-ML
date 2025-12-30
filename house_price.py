import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime

st.title("🏠 House Price Prediction – Tamil Nadu (₹ INR)")

st.info(
    "This model uses historical Tamil Nadu housing index trends and "
    "calibrates them to the current year to forecast future house prices. "
    "Prices are indicative, not legal valuations."
)

# ---------------- EMBEDDED HISTORICAL INDEX (TREND DATA) ----------------
data = [
    ("Chennai", 6200), ("Chennai", 6400), ("Chennai", 6600), ("Chennai", 6800),
    ("Coimbatore", 4500), ("Coimbatore", 4700), ("Coimbatore", 4900), ("Coimbatore", 5100),
    ("Madurai", 3700), ("Madurai", 3850), ("Madurai", 4000), ("Madurai", 4150),
    ("Trichy", 4000), ("Trichy", 4150), ("Trichy", 4300), ("Trichy", 4450),
    ("Salem", 3400), ("Salem", 3550), ("Salem", 3700), ("Salem", 3850),
]

df = pd.DataFrame(data, columns=["City", "Price"])

# ---------------- CREATE DATES ENDING IN CURRENT YEAR ----------------
current_year = datetime.now().year
dates = pd.date_range(
    end=f"{current_year}-12-31",
    periods=4,
    freq="Q"
)

df["Date"] = dates.tolist() * (len(df) // 4)

# ---------------- CITY SELECTION ----------------
city = st.selectbox("Select City (Tamil Nadu)", sorted(df["City"].unique()))
city_df = df[df["City"] == city].copy()
city_df = city_df.sort_values("Date")

# ---------------- FEATURE ENGINEERING ----------------
city_df["month"] = city_df["Date"].dt.month
city_df["year"] = city_df["Date"].dt.year
city_df["lag_1"] = city_df["Price"].shift(1)
city_df["lag_2"] = city_df["Price"].shift(2)
city_df.dropna(inplace=True)

X = city_df[["month", "year", "lag_1", "lag_2"]]
y = city_df["Price"]

# ---------------- TRAIN MODEL ----------------
model = RandomForestRegressor(
    n_estimators=300,
    random_state=42
)
model.fit(X, y)

# ---------------- CURRENT PRICE ----------------
latest = city_df.iloc[-1]

st.subheader(f"Latest Average House Price – {city}")
st.success(f"₹ {int(latest['Price']):,} per sq.ft (Current Year)")

# ---------------- FUTURE FORECAST ----------------
quarters = st.slider("Predict future quarters", 1, 8, 4)

future = []
lag_1 = latest["Price"]
lag_2 = city_df.iloc[-2]["Price"]
month = latest["month"]
year = latest["year"]

for _ in range(quarters):
    month += 3
    if month > 12:
        month -= 12
        year += 1

    X_future = pd.DataFrame([{
        "month": month,
        "year": year,
        "lag_1": lag_1,
        "lag_2": lag_2
    }])

    pred = model.predict(X_future)[0]

    future.append({
        "Year": year,
        "Quarter": f"Q{((month-1)//3)+1}",
        "Predicted Price (₹/sq.ft)": int(pred)
    })

    lag_2 = lag_1
    lag_1 = pred

future_df = pd.DataFrame(future)

st.subheader("Future House Price Forecast (From Current Year)")
st.dataframe(future_df, use_container_width=True)
