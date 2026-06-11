"""
Business logic for dashboard calculations.

The service class separates calculations from data loading and presentation.
This makes the prototype easier to test and demonstrates a clean architecture.
"""

from __future__ import annotations

from collections import Counter
from datetime import date
from functools import reduce
from typing import Dict, List, Optional

from .enums import AssessmentStatus, ModuleStatus
from .models import Grade, Student, StudyModule, WrittenAssignment


class DashboardService:
    """Calculates key figures for the Study Progress Dashboard."""

    def __init__(self, student: Student, reference_date: Optional[date] = None):
        """Store the student object used for all dashboard calculations."""

        self.student = student
        self.reference_date = reference_date or date.today()

    @property
    def modules(self) -> List[StudyModule]:
        """Return all modules of the student's study programme."""

        return self.student.study_program.all_modules()

    def completed_ects(self) -> int:
        """Return the total number of ECTS from completed modules.

        The method uses filter/map as a small functional-programming example.
        """

        completed_modules = filter(lambda m: m.module_status == ModuleStatus.COMPLETED, self.modules)
        return sum(map(lambda m: m.ects, completed_modules))

    def total_ects(self) -> int:
        """Return the total ECTS required by the study programme."""

        return self.student.study_program.total_ects

    def ects_completion_percentage(self) -> float:
        """Return ECTS completion as a percentage value."""

        if self.total_ects() == 0:
            return 0.0
        return round((self.completed_ects() / self.total_ects()) * 100, 2)

    def study_start_date(self) -> date:
        """Return the configured study start date as a date object."""

        return date.fromisoformat(self.student.study_start_date)

    def target_completion_date(self) -> date:
        """Return the planned completion date based on the study start date."""

        start_date = self.study_start_date()
        try:
            return start_date.replace(year=start_date.year + self.student.target_duration_years)
        except ValueError:
            # Handles 29 February in leap years by moving to 28 February.
            return start_date.replace(
                year=start_date.year + self.student.target_duration_years,
                day=28,
            )

    def target_duration_months(self) -> int:
        """Return the planned study duration in months."""

        return self.student.target_duration_years * 12

    def elapsed_study_months(self) -> int:
        """Return the number of full months since the study start date."""

        start_date = self.study_start_date()
        elapsed = (self.reference_date.year - start_date.year) * 12
        elapsed += self.reference_date.month - start_date.month
        if self.reference_date.day < start_date.day:
            elapsed -= 1
        return max(elapsed, 0)

    def study_time_used_percentage(self) -> float:
        """Return elapsed study time as a percentage of the planned duration."""

        target_months = self.target_duration_months()
        if target_months == 0:
            return 0.0
        return round((self.elapsed_study_months() / target_months) * 100, 2)

    def completed_modules_count(self) -> int:
        """Return the number of completed modules."""

        return len([module for module in self.modules if module.module_status == ModuleStatus.COMPLETED])

    def pending_assessments_count(self) -> int:
        """Return the number of open assessments requiring attention."""

        open_statuses = {AssessmentStatus.PLANNED, AssessmentStatus.SUBMITTED}
        return sum(
            1
            for module in self.modules
            for assessment in module.assessments
            if assessment.status in open_statuses
        )

    def weighted_grade_average(self) -> Optional[float]:
        """Return the ECTS-weighted average grade.

        Only modules with an available grade are considered. In the German grade
        system, a lower grade value is better.
        """

        graded_modules = [module for module in self.modules if module.current_grade() is not None]
        if not graded_modules:
            return None

        weighted_points = reduce(
            lambda total, module: total + (module.current_grade() or 0.0) * module.ects,
            graded_modules,
            0.0,
        )
        ects_sum = sum(module.ects for module in graded_modules)
        return round(weighted_points / ects_sum, 2) if ects_sum else None

    def grade_target_status(self) -> str:
        """Return a short interpretation of the current average grade."""

        average = self.weighted_grade_average()
        if average is None:
            return "No graded modules available yet."
        target = self.student.target_grade_average
        if average <= target:
            return f"Target reached: current average {average} is at or better than {target}."
        return f"Slightly above target: current average {average}, target {target}."

    def module_status_distribution(self) -> Dict[str, int]:
        """Return a count of modules grouped by module status."""

        counter = Counter(module.module_status.value for module in self.modules)
        return {
            ModuleStatus.COMPLETED.value: counter.get(ModuleStatus.COMPLETED.value, 0),
            ModuleStatus.IN_PROGRESS.value: counter.get(ModuleStatus.IN_PROGRESS.value, 0),
            ModuleStatus.NOT_STARTED.value: counter.get(ModuleStatus.NOT_STARTED.value, 0),
        }

    def ects_by_semester(self) -> List[Dict[str, int]]:
        """Return planned and completed ECTS grouped by semester."""

        result: List[Dict[str, int]] = []
        for semester in self.student.study_program.semesters:
            result.append(
                {
                    "semester": semester.semester_number,
                    "planned_ects": semester.planned_ects(),
                    "completed_ects": semester.completed_ects(),
                }
            )
        return result

    def find_module(self, module_lookup: str) -> Optional[StudyModule]:
        """Find a module by title or internal id.

        The dashboard output shows titles for readability. The id lookup is
        still supported for existing saved data and command examples.
        """

        lookup = module_lookup.strip().lower()
        for module in self.modules:
            if module.title.lower() == lookup or module.module_id.lower() == lookup:
                return module
        return None

    def add_module_to_semester(
        self,
        semester_number: int,
        title: str,
        ects: int,
        status: ModuleStatus = ModuleStatus.NOT_STARTED,
    ) -> StudyModule:
        """Add a new module to a semester and return the created module."""

        for semester in self.student.study_program.semesters:
            if semester.semester_number == semester_number:
                module = StudyModule(
                    module_id=self._next_module_id(),
                    title=title,
                    ects=ects,
                    module_status=status,
                )
                semester.modules.append(module)
                return module
        raise ValueError(f"No semester found with number {semester_number}.")

    def update_module_status(self, module_lookup: str, new_status: ModuleStatus) -> bool:
        """Update a module status by title or id."""

        module = self.find_module(module_lookup)
        if module is None:
            return False
        module.module_status = new_status
        return True

    def set_module_grade(
        self,
        module_lookup: str,
        grade_value: float,
        feedback: str = "",
        graded_date: Optional[str] = None,
    ) -> bool:
        """Enter or update the grade for a module's first assessment.

        If a module has no assessment yet, a simple written assignment record
        is created so the entered grade can be saved in the JSON file.
        """

        module = self.find_module(module_lookup)
        if module is None:
            return False

        entry_date = graded_date or self.reference_date.isoformat()
        grade = Grade(grade_value=grade_value, feedback=feedback, graded_date=entry_date)

        if not module.assessments:
            module.assessments.append(
                WrittenAssignment(
                    assessment_id=self._next_assessment_id(),
                    title=f"{module.title} Assessment",
                    due_date=entry_date,
                    status=AssessmentStatus.PASSED if grade.passed else AssessmentStatus.FAILED,
                    attempt_number=1,
                    grade=grade,
                    submission_date=entry_date,
                )
            )
        else:
            assessment = module.assessments[0]
            assessment.grade = grade
            assessment.status = AssessmentStatus.PASSED if grade.passed else AssessmentStatus.FAILED

        if grade.passed:
            module.module_status = ModuleStatus.COMPLETED
        return True

    def _next_module_id(self) -> str:
        """Create the next internal module id for JSON persistence."""

        return self._next_id("MOD", [module.module_id for module in self.modules])

    def _next_assessment_id(self) -> str:
        """Create the next internal assessment id for JSON persistence."""

        assessment_ids = [
            assessment.assessment_id
            for module in self.modules
            for assessment in module.assessments
        ]
        return self._next_id("ASM", assessment_ids)

    @staticmethod
    def _next_id(prefix: str, existing_ids: List[str]) -> str:
        """Return the next internal id using the existing prefix-number style."""

        numbers = []
        for item_id in existing_ids:
            if item_id.startswith(f"{prefix}-"):
                try:
                    numbers.append(int(item_id.split("-", 1)[1]))
                except ValueError:
                    continue
        return f"{prefix}-{max(numbers, default=0) + 1:03d}"

    def dashboard_summary(self) -> Dict[str, object]:
        """Return the most important dashboard values in one dictionary."""

        return {
            "student_name": self.student.full_name,
            "study_program": self.student.study_program.program_name,
            "degree_type": self.student.study_program.degree_type.value,
            "study_start_date": self.student.study_start_date,
            "target_duration_years": self.student.target_duration_years,
            "target_completion_date": self.target_completion_date().isoformat(),
            "elapsed_study_months": self.elapsed_study_months(),
            "target_duration_months": self.target_duration_months(),
            "study_time_used_percentage": self.study_time_used_percentage(),
            "target_grade_average": self.student.target_grade_average,
            "completed_ects": self.completed_ects(),
            "total_ects": self.total_ects(),
            "completion_percentage": self.ects_completion_percentage(),
            "current_grade_average": self.weighted_grade_average(),
            "completed_modules": self.completed_modules_count(),
            "total_modules": len(self.modules),
            "pending_assessments": self.pending_assessments_count(),
            "grade_status": self.grade_target_status(),
        }
