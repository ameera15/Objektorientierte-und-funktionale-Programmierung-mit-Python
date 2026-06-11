"""Basic unit tests for the Study Progress Dashboard service layer."""

import tempfile
import unittest
from datetime import date
from pathlib import Path

from src.models import Grade
from src.repository import StudyDataRepository
from src.services import DashboardService


class DashboardServiceTest(unittest.TestCase):
    """Tests for the dashboard calculation logic."""

    def setUp(self):
        data_file = Path(__file__).resolve().parents[1] / "data" / "amirah_dashboard_data.json"
        student = StudyDataRepository(data_file).load_student()
        self.student = student
        self.service = DashboardService(student, reference_date=date(2026, 6, 10))

    def test_completed_ects(self):
        self.assertEqual(self.service.completed_ects(), 96)

    def test_total_ects(self):
        self.assertEqual(self.service.total_ects(), 180)

    def test_percentage(self):
        self.assertAlmostEqual(self.service.ects_completion_percentage(), 53.33)

    def test_grade_average(self):
        self.assertAlmostEqual(self.service.weighted_grade_average(), 2.1)

    def test_pending_assessments(self):
        self.assertEqual(self.service.pending_assessments_count(), 4)

    def test_time_progress(self):
        self.assertEqual(self.service.elapsed_study_months(), 17)
        self.assertEqual(self.service.target_duration_months(), 36)
        self.assertAlmostEqual(self.service.study_time_used_percentage(), 47.22)
        self.assertEqual(self.service.target_completion_date().isoformat(), "2028-01-01")

    def test_grade_passed_is_derived(self):
        self.assertTrue(Grade(grade_value=4.0).passed)
        self.assertFalse(Grade(grade_value=4.3).passed)

    def test_json_save_and_load(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_file = Path(temp_dir) / "dashboard_data.json"
            repository = StudyDataRepository(data_file)

            repository.save_student(self.student)
            reloaded_student = repository.load_student()
            reloaded_service = DashboardService(reloaded_student, reference_date=date(2026, 6, 10))

            self.assertEqual(reloaded_student.full_name, "Amirah")
            self.assertEqual(reloaded_student.study_start_date, "2025-01-01")
            self.assertEqual(reloaded_student.study_program.degree_type.value, "Bachelor of Science")
            self.assertEqual(reloaded_service.completed_ects(), 96)


if __name__ == "__main__":
    unittest.main()
