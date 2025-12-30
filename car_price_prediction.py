import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

st.title("🚗 Car Price Prediction – India (Variant Based, TN Only)")

# ---------------- Load Dataset ----------------
url = "https://archive.ics.uci.edu/ml/machine-learning-databases/autos/imports-85.data"

columns = [
    "symboling","normalized-losses","make","fuel-type","aspiration",
    "num-of-doors","body-style","drive-wheels","engine-location",
    "wheel-base","length","width","height","curb-weight","engine-type",
    "num-of-cylinders","engine-size","fuel-system","bore","stroke",
    "compression-ratio","horsepower","peak-rpm","city-mpg","highway-mpg",
    "price"
]

df = pd.read_csv(url, names=columns)
df.replace("?", pd.NA, inplace=True)
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df = df.dropna()

num_cols = ["engine-size","horsepower","curb-weight","city-mpg","highway-mpg"]
df[num_cols] = df[num_cols].apply(pd.to_numeric)

X = df[num_cols]
y = df["price"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(n_estimators=300, random_state=42)
model.fit(X_train, y_train)

USD_TO_INR = 83
MPG_TO_KMPL = 0.425

# ---------------- User Selections ----------------
brand = st.selectbox("Brand", ["Mahindra Thar", "Hyundai Creta", "Maruti Swift"])

variant = st.selectbox("Variant", ["Base", "Mid", "Top"])
fuel = st.selectbox("Fuel Type", ["Petrol", "Diesel"])
transmission = st.selectbox("Transmission", ["Manual", "Automatic"])
colour = st.selectbox("Colour", ["White", "Black", "Red", "Blue", "Dual-tone"])

area = st.selectbox(
    "Tamil Nadu Area",
    ["Chennai","Coimbatore","Madurai","Trichy","Salem","Tirunelveli","Other District"]
)

# ---------------- Default Specs by Brand ----------------
brand_specs = {
    "Mahindra Thar": [2000, 130, 1750, 8.0, 10.0],
    "Hyundai Creta": [1500, 115, 1400, 16.0, 18.0],
    "Maruti Swift": [1200, 89, 950, 20.0, 22.0]
}

engine_size, horsepower, weight, city_kmpl, highway_kmpl = brand_specs[brand]

city_mpg = city_kmpl / MPG_TO_KMPL
highway_mpg = highway_kmpl / MPG_TO_KMPL

# ---------------- Prediction ----------------
if st.button("Predict Price"):
    base_input = pd.DataFrame([[
        engine_size, horsepower, weight, city_mpg, highway_mpg
    ]], columns=num_cols)

    ex_showroom = model.predict(base_input)[0] * USD_TO_INR

    # Adjustments
    if variant == "Mid": ex_showroom += 100000
    if variant == "Top": ex_showroom += 250000

    if fuel == "Diesel": ex_showroom += 120000
    if transmission == "Automatic": ex_showroom += 150000

    if colour in ["Red","Blue"]: ex_showroom += 15000
    if colour == "Dual-tone": ex_showroom += 25000

    rto_rates = {
        "Chennai": 0.11,
        "Coimbatore": 0.10,
        "Madurai": 0.09,
        "Trichy": 0.09,
        "Salem": 0.09,
        "Tirunelveli": 0.08,
        "Other District": 0.08
    }

    rto = ex_showroom * rto_rates[area]
    insurance = ex_showroom * 0.03
    other = 25000

    on_road = ex_showroom + rto + insurance + other

    st.success(f"Ex-Showroom Price: ₹{round(ex_showroom,0):,}")
    st.success(f"On-Road Price (TN): ₹{round(on_road,0):,}")
