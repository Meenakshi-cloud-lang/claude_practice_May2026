import re
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:8501"


@pytest.fixture(autouse=True)
def wait_for_app(page: Page):
    page.goto(BASE_URL)
    # Wait until Streamlit has finished loading
    page.wait_for_selector("[data-testid='stAppViewContainer']", timeout=15000)
    page.wait_for_load_state("networkidle")


# --- Page Load ---

class TestPageLoad:
    def test_title_is_visible(self, page: Page):
        expect(page).to_have_title(re.compile("Patient Health Analyzer", re.IGNORECASE))

    def test_heading_visible(self, page: Page):
        expect(page.get_by_text("Patient Health Analyzer", exact=False).first).to_be_visible()

    def test_results_section_visible(self, page: Page):
        expect(page.get_by_text("Patient Results", exact=False)).to_be_visible()

    def test_chart_section_visible(self, page: Page):
        expect(page.get_by_text("Health Category Distribution", exact=False)).to_be_visible()

    def test_summary_section_visible(self, page: Page):
        expect(page.get_by_text("Summary", exact=False)).to_be_visible()


# --- Patient Table ---

class TestPatientTable:
    def test_default_patients_shown(self, page: Page):
        # Streamlit dataframe uses a virtualized grid; cells are in the DOM but
        # only painted when scrolled into view — use to_be_attached() instead.
        for name in ["Alice", "Bob", "Carol", "David", "Eve", "Frank"]:
            expect(page.get_by_text(name, exact=True).first).to_be_attached()

    def test_healthy_category_shown(self, page: Page):
        expect(page.locator("[data-testid^='glide-cell']").filter(has_text="Healthy").first).to_be_attached()

    def test_at_risk_category_shown(self, page: Page):
        expect(page.locator("[data-testid^='glide-cell']").filter(has_text="At Risk").first).to_be_attached()

    def test_critical_category_shown(self, page: Page):
        expect(page.locator("[data-testid^='glide-cell']").filter(has_text="Critical").first).to_be_attached()

    def test_dataframe_rendered(self, page: Page):
        expect(page.locator("[data-testid='stDataFrame']")).to_be_visible()


# --- Chart ---

class TestChart:
    def test_chart_image_rendered(self, page: Page):
        # Streamlit renders matplotlib charts as images inside stImage
        expect(page.locator("[data-testid='stImage']")).to_be_visible()


# --- Summary Metrics ---

class TestSummaryMetrics:
    def test_healthy_metric_visible(self, page: Page):
        expect(page.get_by_role("paragraph").filter(has_text="🟢 Healthy")).to_be_visible()

    def test_at_risk_metric_visible(self, page: Page):
        expect(page.get_by_role("paragraph").filter(has_text="🟠 At Risk")).to_be_visible()

    def test_critical_metric_visible(self, page: Page):
        expect(page.get_by_role("paragraph").filter(has_text="🔴 Critical")).to_be_visible()

    def test_healthy_count_is_two(self, page: Page):
        # Alice and David are Healthy
        metrics = page.locator("[data-testid='stMetric']")
        healthy_metric = metrics.nth(0)
        expect(healthy_metric.get_by_text("2")).to_be_visible()

    def test_at_risk_count_is_two(self, page: Page):
        # Bob and Eve are At Risk
        metrics = page.locator("[data-testid='stMetric']")
        at_risk_metric = metrics.nth(1)
        expect(at_risk_metric.get_by_text("2")).to_be_visible()

    def test_critical_count_is_two(self, page: Page):
        # Carol and Frank are Critical
        metrics = page.locator("[data-testid='stMetric']")
        critical_metric = metrics.nth(2)
        expect(critical_metric.get_by_text("2")).to_be_visible()


# --- Add Patient Form ---

class TestAddPatientForm:
    def _open_form(self, page: Page):
        expander = page.get_by_text("➕ Add a New Patient", exact=False)
        expander.click()
        page.wait_for_selector("input[aria-label='Name']", timeout=5000)

    def test_form_expander_visible(self, page: Page):
        expect(page.get_by_text("➕ Add a New Patient", exact=False)).to_be_visible()

    def test_form_opens_on_click(self, page: Page):
        self._open_form(page)
        expect(page.get_by_label("Name")).to_be_visible()

    def test_add_healthy_patient(self, page: Page):
        self._open_form(page)
        page.get_by_label("Name").fill("Grace")
        # height=170cm, weight=65kg → BMI=22.5 → Healthy
        page.locator("input[aria-label='Height (cm)']").fill("170")
        page.locator("input[aria-label='Weight (kg)']").fill("65")
        page.locator("input[aria-label='Blood Pressure (mmHg)']").fill("110")
        page.locator("input[aria-label='Glucose (mg/dL)']").fill("85")
        page.get_by_role("button", name="Add Patient").click()
        page.wait_for_load_state("networkidle")
        expect(page.get_by_text("Grace", exact=True).first).to_be_attached()

    def test_add_critical_patient(self, page: Page):
        self._open_form(page)
        page.get_by_label("Name").fill("Henry")
        # height=170cm, weight=120kg → BMI=41.5 → Critical
        page.locator("input[aria-label='Height (cm)']").fill("170")
        page.locator("input[aria-label='Weight (kg)']").fill("120")
        page.locator("input[aria-label='Blood Pressure (mmHg)']").fill("160")
        page.locator("input[aria-label='Glucose (mg/dL)']").fill("250")
        page.get_by_role("button", name="Add Patient").click()
        page.wait_for_load_state("networkidle")
        expect(page.get_by_text("Henry", exact=True).first).to_be_attached()

    def test_bmi_shown_in_success_message(self, page: Page):
        self._open_form(page)
        page.get_by_label("Name").fill("Ivy")
        page.locator("input[aria-label='Height (cm)']").fill("175")
        page.locator("input[aria-label='Weight (kg)']").fill("70")
        page.locator("input[aria-label='Blood Pressure (mmHg)']").fill("115")
        page.locator("input[aria-label='Glucose (mg/dL)']").fill("90")
        page.get_by_role("button", name="Add Patient").click()
        page.wait_for_load_state("networkidle")
        expect(page.get_by_text("BMI:", exact=False)).to_be_visible()

    def test_empty_name_shows_warning(self, page: Page):
        self._open_form(page)
        page.get_by_label("Name").fill("")
        page.get_by_role("button", name="Add Patient").click()
        page.wait_for_load_state("networkidle")
        expect(page.get_by_text("Please enter a patient name.", exact=False)).to_be_visible()
