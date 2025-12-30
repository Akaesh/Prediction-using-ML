import streamlit as st

st.title("🧬 Cancer Risk Monitoring – 6 Month Follow-Up (Patient Based)")

st.info(
    "This tool provides cancer risk assessment for follow-up monitoring only. "
    "It is NOT a medical diagnosis."
)

# ---------------- BASELINE (TODAY) ----------------
st.subheader("Patient Details – Baseline (Today)")

age = st.number_input("Age", 18, 100, 45)
family_history = st.selectbox("Family History of Cancer", ["No", "Yes"])
smoking = st.selectbox("Smoking Habit", ["No", "Yes"])
alcohol = st.selectbox("Alcohol Consumption", ["No", "Yes"])
obesity = st.selectbox("Obesity / Overweight", ["No", "Yes"])
physical_activity = st.selectbox("Regular Physical Activity", ["Yes", "No"])
previous_benign = st.selectbox("Previous Benign Tumor", ["No", "Yes"])

def calculate_risk(age, family, smoke, alcohol, obesity, activity, benign):
    risk = 0
    if age >= 50: risk += 2
    if family == "Yes": risk += 3
    if smoke == "Yes": risk += 3
    if alcohol == "Yes": risk += 2
    if obesity == "Yes": risk += 2
    if activity == "No": risk += 1
    if benign == "Yes": risk += 2
    return risk

baseline_risk = calculate_risk(
    age, family_history, smoking, alcohol,
    obesity, physical_activity, previous_benign
)

st.subheader("6-Month Follow-Up Update")

smoking_6m = st.selectbox("Smoking (6-Month)", ["No", "Yes"], key="s6")
alcohol_6m = st.selectbox("Alcohol (6-Month)", ["No", "Yes"], key="a6")
obesity_6m = st.selectbox("Obesity (6-Month)", ["No", "Yes"], key="o6")
activity_6m = st.selectbox("Physical Activity (6-Month)", ["Yes", "No"], key="p6")

followup_risk = calculate_risk(
    age + 1, family_history, smoking_6m, alcohol_6m,
    obesity_6m, activity_6m, previous_benign
)

# ---------------- RESULT ----------------
if st.button("Evaluate 6-Month Risk Change"):
    st.subheader("Risk Evaluation Result")

    if followup_risk > baseline_risk:
        st.warning("⚠️ Cancer Risk Increased")
        st.write("Recommendation: Clinical review and diagnostic screening advised.")
    elif followup_risk < baseline_risk:
        st.success("📉 Cancer Risk Reduced")
        st.write("Recommendation: Continue healthy lifestyle and monitoring.")
    else:
        st.info("✅ Cancer Risk Stable")
        st.write("Recommendation: Continue routine 6-month follow-up.")

    st.write(f"Baseline Risk Score: {baseline_risk}")
    st.write(f"6-Month Risk Score: {followup_risk}")
