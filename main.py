from analyzer import analyze_patients
from visualizer import plot_health_categories

SAMPLE_PATIENTS = [
    {"name": "Alice",   "bmi": 22.5, "blood_pressure": 115, "glucose": 90},
    {"name": "Bob",     "bmi": 27.0, "blood_pressure": 125, "glucose": 105},
    {"name": "Carol",   "bmi": 36.0, "blood_pressure": 145, "glucose": 210},
    {"name": "David",   "bmi": 24.0, "blood_pressure": 118, "glucose": 95},
    {"name": "Eve",     "bmi": 29.5, "blood_pressure": 130, "glucose": 115},
    {"name": "Frank",   "bmi": 38.0, "blood_pressure": 155, "glucose": 220},
]


def main():
    results = analyze_patients(SAMPLE_PATIENTS)

    print(f"{'Name':<10} {'BMI':>6} {'BP':>6} {'Glucose':>8} {'Category'}")
    print("-" * 45)
    for r in results:
        print(f"{r['name']:<10} {r['bmi']:>6.1f} {r['blood_pressure']:>6} {r['glucose']:>8} {r['category']}")

    plot_health_categories(results)


if __name__ == "__main__":
    main()
