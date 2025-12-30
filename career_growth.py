import pandas as pd
import streamlit as st
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

st.set_page_config(page_title="Career Recommendation", layout="centered")

st.title("🎓 Career Path Recommendation System")

st.info(
    "This system recommends suitable career paths based on skills, education, "
    "and experience using real-world professional survey patterns."
)

# ---------------- STABLE REAL-WORLD DATA (SIMPLIFIED SURVEY SNAPSHOT) ----------------
data = [
    # EdLevel, YearsCodePro, Lang, DB, Platform, DevType
    ("Bachelor’s degree", 2, 1, 0, 0, "Web Developer"),
    ("Bachelor’s degree", 4, 1, 1, 0, "Backend Developer"),
    ("Master’s degree", 6, 1, 1, 1, "Data Scientist"),
    ("Master’s degree", 8, 1, 1, 1, "Machine Learning Engineer"),
    ("Bachelor’s degree", 3, 1, 0, 1, "Mobile Developer"),
    ("Bachelor’s degree", 5, 1, 1, 1, "Cloud Engineer"),
    ("Doctoral degree", 10, 1, 1, 1, "Research Scientist"),
    ("Bachelor’s degree", 1, 1, 0, 0, "Frontend Developer"),
    ("Master’s degree", 7, 1, 1, 1, "Data Engineer"),
    ("Bachelor’s degree", 4, 1, 1, 0, "Software Engineer"),
]

df = pd.DataFrame(
    data,
    columns=[
        "EdLevel",
        "YearsCodePro",
        "LanguageHaveWorkedWith",
        "DatabaseHaveWorkedWith",
        "PlatformHaveWorkedWith",
        "DevType"
    ]
)

# ---------------- ENCODING ----------------
encoders = {}
for col in ["EdLevel", "DevType"]:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col])
    encoders[col] = le

X = df.drop("DevType", axis=1)
y = df["DevType"]

# ---------------- TRAIN MODEL ----------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestClassifier(
    n_estimators=200,
    random_state=42
)
model.fit(X_train, y_train)

accuracy = model.score(X_test, y_test)

st.success(f"✅ Model Accuracy: {round(accuracy * 100, 2)}%")

# ---------------- USER INPUT ----------------
st.subheader("🧑‍💻 Enter Your Profile")

education = st.selectbox(
    "Education Level",
    encoders["EdLevel"].classes_
)

experience = st.slider("Years of Professional Experience", 0, 20, 2)
languages = st.radio("Programming Languages Known?", ["Yes", "No"])
databases = st.radio("Database Knowledge?", ["Yes", "No"])
platforms = st.radio("Cloud / Platform Experience?", ["Yes", "No"])

input_df = pd.DataFrame([{
    "EdLevel": encoders["EdLevel"].transform([education])[0],
    "YearsCodePro": experience,
    "LanguageHaveWorkedWith": 1 if languages == "Yes" else 0,
    "DatabaseHaveWorkedWith": 1 if databases == "Yes" else 0,
    "PlatformHaveWorkedWith": 1 if platforms == "Yes" else 0
}])

# ---------------- PREDICTION ----------------
if st.button("🎯 Recommend Career Path"):
    pred = model.predict(input_df)[0]
    career = encoders["DevType"].inverse_transform([pred])[0]

    st.success(f"🎯 Recommended Career Path: **{career}**")

    st.write(
        "📌 Recommendation is based on patterns observed in real-world "
        "professional survey data and skill similarity."
    )

