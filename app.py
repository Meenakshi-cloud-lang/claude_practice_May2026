import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import Counter
from analyzer import calculate_bmi, categorize_patient, analyze_patients

st.set_page_config(page_title="Patient Health Analyzer", page_icon="🏥", layout="wide")
st.title("🏥 Patient Health Analyzer")

if "patients" not in st.session_state:
    st.session_state.patients = [
        {"name": "Alice",  "height_cm": 165, "weight_kg": 61.0, "blood_pressure": 115, "glucose": 90},
        {"name": "Bob",    "height_cm": 175, "weight_kg": 83.0, "blood_pressure": 125, "glucose": 105},
        {"name": "Carol",  "height_cm": 160, "weight_kg": 92.0, "blood_pressure": 145, "glucose": 210},
        {"name": "David",  "height_cm": 170, "weight_kg": 69.0, "blood_pressure": 118, "glucose": 95},
        {"name": "Eve",    "height_cm": 168, "weight_kg": 83.0, "blood_pressure": 130, "glucose": 115},
        {"name": "Frank",  "height_cm": 172, "weight_kg": 112.0, "blood_pressure": 155, "glucose": 220},
    ]

# --- Add Patient Form ---
with st.expander("➕ Add a New Patient", expanded=False):
    with st.form("add_patient"):
        col1, col2, col3, col4, col5 = st.columns(5)
        name       = col1.text_input("Name")
        height_cm  = col2.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0, step=0.5)
        weight_kg  = col3.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=70.0, step=0.5)
        bp         = col4.number_input("Blood Pressure (mmHg)", min_value=60, max_value=200, value=110)
        glucose    = col5.number_input("Glucose (mg/dL)", min_value=50, max_value=400, value=90)
        submitted  = st.form_submit_button("Add Patient")

    if submitted:
        if not name.strip():
            st.warning("Please enter a patient name.")
        else:
            bmi = calculate_bmi(height_cm, weight_kg)
            st.session_state.patients.append({
                "name": name.strip(),
                "height_cm": height_cm,
                "weight_kg": weight_kg,
                "blood_pressure": bp,
                "glucose": glucose,
            })
            st.success(f"Patient '{name.strip()}' added. (BMI: {bmi})")

# --- Compute BMI then analyze ---
for p in st.session_state.patients:
    p["bmi"] = calculate_bmi(p["height_cm"], p["weight_kg"])

results = analyze_patients(st.session_state.patients)

# --- Results Table ---
st.subheader("Patient Results")

CATEGORY_COLOR = {"Healthy": "🟢", "At Risk": "🟠", "Critical": "🔴"}

rows = [
    {
        "Name": r["name"],
        "Height (cm)": r["height_cm"],
        "Weight (kg)": r["weight_kg"],
        "BMI": r["bmi"],
        "Blood Pressure": r["blood_pressure"],
        "Glucose": r["glucose"],
        "Category": f"{CATEGORY_COLOR.get(r['category'], '')} {r['category']}",
    }
    for r in results
]
st.dataframe(rows, use_container_width=True)

# --- Chart ---
st.subheader("Health Category Distribution")

categories = ["Healthy", "At Risk", "Critical"]
counts = Counter(r["category"] for r in results)
values = [counts.get(cat, 0) for cat in categories]
colors = ["#4CAF50", "#FF9800", "#F44336"]

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(categories, values, color=colors, edgecolor="black", width=0.5)
for bar, value in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05, str(value),
            ha="center", va="bottom", fontweight="bold")
ax.set_xlabel("Health Category")
ax.set_ylabel("Number of Patients")
ax.set_title("Patient Count by Health Category", fontsize=13, fontweight="bold")
ax.set_ylim(0, max(values) + 2 if values else 5)
plt.tight_layout()
st.pyplot(fig)
plt.close()

# --- Summary metrics ---
st.subheader("Summary")
m1, m2, m3 = st.columns(3)
m1.metric("🟢 Healthy",  counts.get("Healthy", 0))
m2.metric("🟠 At Risk",  counts.get("At Risk", 0))
m3.metric("🔴 Critical", counts.get("Critical", 0))
