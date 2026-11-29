import streamlit as st
import pandas as pd
import hashlib

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(page_title="Credit Passport | UN SDG 10", page_icon="🛡️", layout="wide")

st.title("🛡️ Credit Passport: Privacy-First Rent & Tax Credit Scoring")
st.markdown("**UN SDG 10 (Reduced Inequalities)** — *Turning verified rent and tax payments into mortgage readiness without exposing private bank data.*")
st.divider()

# ==========================================
# SIDEBAR: USER INPUTS & SIMULATION CONTROLS
# ==========================================
st.sidebar.header("1. Open Banking Feed Simulator")
net_income = st.sidebar.slider("Monthly Net Income (£)", min_value=1200, max_value=6000, value=2100, step=100)
monthly_rent = st.sidebar.slider("Monthly Rent Paid (£)", min_value=400, max_value=3000, value=950, step=50)
council_tax = st.sidebar.slider("Monthly Council Tax (£)", min_value=80, max_value=350, value=140, step=10)

st.sidebar.header("2. Life Events & Fraud Test")
hardship_month = st.sidebar.selectbox(
    "Simulate Verified Medical/Emergency Buffer:",
    options=["None", "Month 10", "Month 14", "Month 18"],
    index=2
)
simulate_fraud = st.sidebar.checkbox("Test Anti-Fraud Filter (Fake Friend Transfer)", value=False)

# ==========================================
# CORE SCORING & ANTI-FRAUD ENGINE
# ==========================================
S_MIN, S_MAX, BASE_SCORE = 300, 999, 520
ALPHA, GAMMA, BETA = 0.06, 0.40, 35
PRIME_THRESHOLD = 750

def run_simulation():
    score = BASE_SCORE
    hardship_used = 0
    rows = []

    for m in range(1, 25):
        # Check if user triggered a verified hardship buffer this month
        is_hardship = (hardship_month == f"Month {m}")

        if is_hardship and hardship_used < 2:
            hardship_used += 1
            w_t = 1.0
            status = "Hardship Buffered (Score Protected)"
        else:
            burden_ratio = (monthly_rent + council_tax) / net_income
            w_t = 1.0 + GAMMA * burden_ratio
            score = score + ALPHA * w_t * (S_MAX - score)
            status = "Verified On-Time (Open Banking)"

        score = round(min(S_MAX, score), 1)
        rows.append({
            "Month": m,
            "Credit Passport Score": score,
            "Traditional Score (Thin File)": BASE_SCORE,
            "Prime Mortgage Threshold": PRIME_THRESHOLD,
            "Resilience Weight (w)": round(w_t, 2),
            "Status": status
        })

    return pd.DataFrame(rows)

df = run_simulation()
final_score = df["Credit Passport Score"].iloc[-1]
burden_pct = round(((monthly_rent + council_tax) / net_income) * 100, 1)

# ==========================================
# MAIN DASHBOARD DISPLAY
# ==========================================
col1, col2, col3 = st.columns(3)
col1.metric("Starting Thin-File Score", f"{BASE_SCORE}", "Credit Invisible")
col2.metric("24-Month Credit Passport Score", f"{final_score}", f"+{round(final_score - BASE_SCORE, 1)} pts")
col3.metric("Housing + Tax Burden", f"{burden_pct}%", f"Resilience Weight: {df['Resilience Weight (w)'].iloc[0]}x")

st.subheader("📈 24-Month Score Trajectory vs. Traditional Credit Bureaus")
chart_data = df.set_index("Month")[["Credit Passport Score", "Traditional Score (Thin File)", "Prime Mortgage Threshold"]]
st.line_chart(chart_data)

# ==========================================
# ANTI-FRAUD & ZK-SNARK BADGE GENERATOR
# ==========================================
st.divider()
left_col, right_col = st.columns(2)

with left_col:
    st.subheader("🔍 Open Banking Anti-Fraud Check")
    if simulate_fraud:
        st.error("🚨 **BLOCKED: Synthetic Rent Fraud Detected!**\n\nRecipient `FRIEND_99` is not a registered landlord/council, and a circular £1,000 bounce-back transfer was detected within 48 hours. **Score update rejected.**")
    else:
        st.success("✅ **VERIFIED COUNTERPARTIES**\n\n• Rent recipient matched to registered UK Letting Agent / Housing Association.\n• Council Tax matched to `GOV_UK_LOCAL_AUTHORITY`.\n• Zero circular peer-to-peer transfers detected.")

with right_col:
    st.subheader("🔐 Zero-Knowledge Proof (zk-SNARK) Badge")
    if st.button("Generate Lender Verification Badge"):
        meets_threshold = final_score >= PRIME_THRESHOLD
        proof_hash = hashlib.sha256(f"ZK_PROOF:{meets_threshold}:{final_score}".encode()).hexdigest()[:20]

        if meets_threshold:
            st.success(f"**PASS — Eligible for Prime Mortgage Rates**\n\n• **Cryptographic Proof ID:** `pi_{proof_hash}`\n• **Statement Proven:** `Score >= {PRIME_THRESHOLD}`\n• **Private Salary/Spending Exposed:** `0 bytes (Zero-Knowledge)`")
        else:
            st.warning(f"**PENDING — Score ({final_score}) below {PRIME_THRESHOLD} threshold.** Keep building verified payments.")
