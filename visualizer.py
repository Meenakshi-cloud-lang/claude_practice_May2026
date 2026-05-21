import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from collections import Counter


def plot_health_categories(patient_results: list[dict], output_path: str = "health_categories.png") -> None:
    categories = ["Healthy", "At Risk", "Critical"]
    counts = Counter(p["category"] for p in patient_results)
    values = [counts.get(cat, 0) for cat in categories]
    colors = ["#4CAF50", "#FF9800", "#F44336"]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(categories, values, color=colors, edgecolor="black", width=0.5)

    for bar, value in zip(bars, values):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1, str(value),
                 ha="center", va="bottom", fontweight="bold")

    plt.title("Patient Count by Health Category", fontsize=14, fontweight="bold")
    plt.xlabel("Health Category")
    plt.ylabel("Number of Patients")
    plt.ylim(0, max(values) + 2 if values else 5)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()
    print(f"Chart saved to {output_path}")
