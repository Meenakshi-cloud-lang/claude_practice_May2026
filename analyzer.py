def calculate_bmi(height_cm: float, weight_kg: float) -> float:
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 1)


def categorize_patient(bmi: float, blood_pressure: float, glucose: float) -> str:
    critical = (bmi >= 35) or (blood_pressure >= 140) or (glucose >= 200)
    at_risk = (bmi >= 25) or (blood_pressure >= 120) or (glucose >= 100)

    if critical:
        return "Critical"
    elif at_risk:
        return "At Risk"
    return "Healthy"


def analyze_patients(patients: list[dict]) -> list[dict]:
    results = []
    for patient in patients:
        category = categorize_patient(
            patient["bmi"],
            patient["blood_pressure"],
            patient["glucose"],
        )
        results.append({**patient, "category": category})
    return results
