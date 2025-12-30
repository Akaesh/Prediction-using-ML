import streamlit as st
import math

st.set_page_config(page_title="Bank Loan Approval System", layout="centered")

st.title("🏦 Real-Time Loan Approval System (Bank Logic)")

st.info(
    "This system evaluates loan eligibility using real-time applicant data "
    "and standard banking risk rules (income, EMI burden, credit history)."
)

# ---------------- USER INPUT ----------------
st.subheader("📄 Applicant Details")

app_income = st.number_input("Applicant Monthly Income (₹)", 5000, 500000, 30000)
co_income = st.number_input("Co-Applicant Monthly Income (₹)", 0, 500000, 0)
loan_amount = st.number_input("Loan Amount (₹)", 50000, 5000000, 500000)
loan_years = st.slider("Loan Tenure (Years)", 1, 30, 20)
credit_score = st.slider("Credit Score (CIBIL)", 300, 900, 720)
existing_emi = st.number_input("Existing Monthly EMIs (₹)", 0, 200000, 0)

property_area = st.selectbox(
    "Property Area",
    ["Urban", "Semiurban", "Rural"]
)

interest_rate = 9.0  # typical home loan rate

# ---------------- EMI CALCULATION ----------------
months = loan_years * 12
monthly_rate = interest_rate / (12 * 100)

emi = (
    loan_amount * monthly_rate * (1 + monthly_rate) ** months
) / ((1 + monthly_rate) ** months - 1)

total_income = app_income + co_income
dti = (emi + existing_emi) / total_income

# ---------------- RISK SCORING ----------------
score = 0

# Credit score impact
if credit_score >= 750:
    score += 40
elif credit_score >= 700:
    score += 30
elif credit_score >= 650:
    score += 20
else:
    score += 5

# DTI impact
if dti <= 0.35:
    score += 30
elif dti <= 0.45:
    score += 20
else:
    score += 5

# Income stability
if total_income >= 100000:
    score += 15
elif total_income >= 50000:
    score += 10
else:
    score += 5

# Property area
if property_area == "Urban":
    score += 15
elif property_area == "Semiurban":
    score += 10
else:
    score += 5

approval_probability = min(score, 100)

# ---------------- OUTPUT ----------------
st.subheader("📊 Loan Evaluation Result")

st.write(f"**Calculated EMI:** ₹ {emi:,.0f}")
st.write(f"**Debt-to-Income Ratio:** {dti:.2f}")
st.write(f"**Approval Probability:** {approval_probability}%")

if approval_probability >= 65:
    st.success("✅ Loan Approved")
elif approval_probability >= 50:
    st.warning("⚠️ Conditional Approval (Higher Risk)")
else:
    st.error("❌ Loan Rejected")

st.caption(
    "Decision is based on standard banking credit risk rules. "
    "Actual bank approval may vary."
)
