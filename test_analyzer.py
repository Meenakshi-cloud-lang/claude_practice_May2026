import os
import tempfile
import pytest
from analyzer import calculate_bmi, categorize_patient, analyze_patients
from visualizer import plot_health_categories


# --- calculate_bmi ---

class TestCalculateBMI:
    def test_normal_bmi(self):
        # 70kg / (1.75m)^2 = 22.9
        assert calculate_bmi(175, 70) == 22.9

    def test_underweight(self):
        # 45kg / (1.70m)^2 = 15.6
        assert calculate_bmi(170, 45) == 15.6

    def test_overweight(self):
        # 90kg / (1.70m)^2 = 31.1
        assert calculate_bmi(170, 90) == 31.1

    def test_obese(self):
        # 120kg / (1.75m)^2 = 39.2
        assert calculate_bmi(175, 120) == 39.2

    def test_result_rounded_to_one_decimal(self):
        result = calculate_bmi(173, 68)
        assert result == round(result, 1)

    def test_tall_patient(self):
        # 80kg / (1.90m)^2 = 22.2
        assert calculate_bmi(190, 80) == 22.2

    def test_short_patient(self):
        # 55kg / (1.50m)^2 = 24.4
        assert calculate_bmi(150, 55) == 24.4


# --- categorize_patient ---

class TestCategorizePatientHealthy:
    def test_all_normal_values(self):
        assert categorize_patient(22.5, 115, 90) == "Healthy"

    def test_bmi_just_below_at_risk(self):
        assert categorize_patient(24.9, 115, 90) == "Healthy"

    def test_bp_just_below_at_risk(self):
        assert categorize_patient(22.5, 119, 90) == "Healthy"

    def test_glucose_just_below_at_risk(self):
        assert categorize_patient(22.5, 115, 99) == "Healthy"


class TestCategorizePatientAtRisk:
    def test_bmi_at_threshold(self):
        assert categorize_patient(25.0, 115, 90) == "At Risk"

    def test_bp_at_threshold(self):
        assert categorize_patient(22.5, 120, 90) == "At Risk"

    def test_glucose_at_threshold(self):
        assert categorize_patient(22.5, 115, 100) == "At Risk"

    def test_all_at_risk_values(self):
        assert categorize_patient(27.0, 125, 105) == "At Risk"

    def test_bmi_just_below_critical(self):
        assert categorize_patient(34.9, 119, 99) == "At Risk"


class TestCategorizePatientCritical:
    def test_bmi_at_critical_threshold(self):
        assert categorize_patient(35.0, 115, 90) == "Critical"

    def test_bp_at_critical_threshold(self):
        assert categorize_patient(22.5, 140, 90) == "Critical"

    def test_glucose_at_critical_threshold(self):
        assert categorize_patient(22.5, 115, 200) == "Critical"

    def test_all_critical_values(self):
        assert categorize_patient(38.0, 155, 220) == "Critical"

    def test_critical_overrides_at_risk(self):
        # bmi triggers at_risk, bp triggers critical — must be Critical
        assert categorize_patient(27.0, 140, 90) == "Critical"


# --- analyze_patients ---

class TestAnalyzePatients:
    def test_returns_same_length(self):
        patients = [
            {"name": "A", "bmi": 22.5, "blood_pressure": 115, "glucose": 90},
            {"name": "B", "bmi": 27.0, "blood_pressure": 125, "glucose": 105},
        ]
        results = analyze_patients(patients)
        assert len(results) == 2

    def test_category_appended_to_dict(self):
        patients = [{"name": "A", "bmi": 22.5, "blood_pressure": 115, "glucose": 90}]
        result = analyze_patients(patients)[0]
        assert "category" in result
        assert result["category"] == "Healthy"

    def test_original_fields_preserved(self):
        patient = {"name": "Alice", "bmi": 22.5, "blood_pressure": 115, "glucose": 90}
        result = analyze_patients([patient])[0]
        assert result["name"] == "Alice"
        assert result["bmi"] == 22.5
        assert result["blood_pressure"] == 115
        assert result["glucose"] == 90

    def test_empty_list(self):
        assert analyze_patients([]) == []

    def test_mixed_categories(self):
        patients = [
            {"name": "Healthy", "bmi": 22.5, "blood_pressure": 115, "glucose": 90},
            {"name": "AtRisk",  "bmi": 27.0, "blood_pressure": 125, "glucose": 105},
            {"name": "Critical","bmi": 36.0, "blood_pressure": 145, "glucose": 210},
        ]
        results = analyze_patients(patients)
        categories = [r["category"] for r in results]
        assert categories == ["Healthy", "At Risk", "Critical"]

    def test_does_not_mutate_input(self):
        patient = {"name": "A", "bmi": 22.5, "blood_pressure": 115, "glucose": 90}
        original = dict(patient)
        analyze_patients([patient])
        assert patient == original


# --- plot_health_categories ---

class TestPlotHealthCategories:
    def test_creates_output_file(self):
        patients = [
            {"category": "Healthy"},
            {"category": "At Risk"},
            {"category": "Critical"},
        ]
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        try:
            plot_health_categories(patients, output_path=path)
            assert os.path.exists(path)
            assert os.path.getsize(path) > 0
        finally:
            os.unlink(path)

    def test_empty_patient_list(self):
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        try:
            plot_health_categories([], output_path=path)
            assert os.path.exists(path)
        finally:
            os.unlink(path)

    def test_all_same_category(self):
        patients = [{"category": "Critical"}] * 5
        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as f:
            path = f.name
        try:
            plot_health_categories(patients, output_path=path)
            assert os.path.exists(path)
        finally:
            os.unlink(path)
