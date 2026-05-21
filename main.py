from analyzer import calculate_bmi, analyze_patients
from visualizer import plot_health_categories

SAMPLE_PATIENTS = [
    {"name": "Alice",  "height_cm": 165, "weight_kg": 61.0,  "blood_pressure": 115, "glucose": 90},
    {"name": "Bob",    "height_cm": 175, "weight_kg": 83.0,  "blood_pressure": 125, "glucose": 105},
    {"name": "Carol",  "height_cm": 160, "weight_kg": 92.0,  "blood_pressure": 145, "glucose": 210},
    {"name": "David",  "height_cm": 170, "weight_kg": 69.0,  "blood_pressure": 118, "glucose": 95},
    {"name": "Eve",    "height_cm": 168, "weight_kg": 83.0,  "blood_pressure": 130, "glucose": 115},
    {"name": "Frank",  "height_cm": 172, "weight_kg": 112.0, "blood_pressure": 155, "glucose": 220},
]


def main():
    for p in SAMPLE_PATIENTS:
        p["bmi"] = calculate_bmi(p["height_cm"], p["weight_kg"])

    results = analyze_patients(SAMPLE_PATIENTS)

    print(f"{'Name':<10} {'Ht(cm)':>7} {'Wt(kg)':>7} {'BMI':>6} {'BP':>6} {'Glucose':>8} {'Category'}")
    print("-" * 60)
    for r in results:
        print(f"{r['name']:<10} {r['height_cm']:>7} {r['weight_kg']:>7.1f} {r['bmi']:>6.1f} {r['blood_pressure']:>6} {r['glucose']:>8} {r['category']}")

    plot_health_categories(results)


if __name__ == "__main__":
    main()
