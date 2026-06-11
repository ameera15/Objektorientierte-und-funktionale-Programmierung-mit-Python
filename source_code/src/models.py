"""
Domain model for the Study Progress Dashboard.

This file implements the main object-oriented model from the portfolio concept:
Student, StudyProgram, Semester, StudyModule, Assessment, WrittenExam,
WrittenAssignment and Grade.

Important object-oriented concepts shown here:
- Classes: each real-world entity is represented by a Python class.
- Abstraction: Assessment is an abstract base class for assessment types.
- Inheritance: WrittenExam and WrittenAssignment inherit from Assessment.
- Composition: StudyProgram owns a list of Semester objects.
- Aggregation: Semester groups several StudyModule objects.
- Association: Student references a StudyProgram.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .enums import AssessmentStatus, AssessmentType, DegreeType, ModuleStatus, SemesterStatus


def _enum_from_value(enum_class: Any, value: str):
    """Return an enum member from its stored string value.

    A small helper keeps JSON loading readable and centralises the conversion
    from stored strings to enum values.
    """

    return enum_class(value)


@dataclass
class Grade:
    """Represents a grade that may be connected to an assessment."""

    grade_value: float
    feedback: str = ""
    graded_date: str = ""

    @property
    def passed(self) -> bool:
        """Return True when the grade is a passing German grade.

        In the German grading system, 4.0 is usually the lowest passing grade.
        This value is calculated instead of stored manually, so the grade and
        pass/fail result cannot contradict each other.
        """

        return self.grade_value <= 4.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert the Grade object into a JSON-serialisable dictionary."""

        return {
            "grade_value": self.grade_value,
            "feedback": self.feedback,
            "graded_date": self.graded_date,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Grade":
        """Create a Grade object from a dictionary."""

        return cls(
            grade_value=float(data["grade_value"]),
            feedback=data.get("feedback", ""),
            graded_date=data.get("graded_date", ""),
        )


@dataclass
class Assessment(ABC):
    """Abstract base class for all assessment types.

    The shared attributes are defined once here. Concrete assessment classes
    add their specific details, for example exam duration or assignment word
    limit. The due date is the general academic deadline for the assessment.
    Exam and assignment subclasses may add a more specific event date.
    """

    assessment_id: str
    title: str
    due_date: str
    status: AssessmentStatus
    attempt_number: int
    grade: Optional[Grade] = None

    @property
    @abstractmethod
    def assessment_type(self) -> AssessmentType:
        """Return the concrete assessment type."""

    def is_open(self) -> bool:
        """Return True if the assessment still requires attention."""

        return self.status in {AssessmentStatus.PLANNED, AssessmentStatus.SUBMITTED}

    @property
    def passed(self) -> bool:
        """Return True when the assessment is passed.

        The result is derived from the grade if a grade exists. If no grade is
        stored yet, the assessment status can still mark older imported data as
        passed.
        """

        if self.status == AssessmentStatus.PASSED:
            return True
        return self.grade is not None and self.grade.passed

    def is_passed(self) -> bool:
        """Return True if the assessment has been passed."""

        return self.passed

    def _base_dict(self) -> Dict[str, Any]:
        """Create the common dictionary part for all assessment subclasses."""

        return {
            "assessment_id": self.assessment_id,
            "title": self.title,
            "due_date": self.due_date,
            "status": self.status.value,
            "attempt_number": self.attempt_number,
            "assessment_type": self.assessment_type.value,
            "grade": self.grade.to_dict() if self.grade else None,
        }

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert the assessment into a JSON-serialisable dictionary."""


@dataclass
class WrittenExam(Assessment):
    """Concrete assessment class for written examinations.

    `due_date` is the general deadline shown in the study plan. `exam_date` is
    the exact date of the written exam.
    """

    exam_date: str = ""
    duration_minutes: int = 90

    @property
    def assessment_type(self) -> AssessmentType:
        """Return the assessment type for written exams."""

        return AssessmentType.WRITTEN_EXAM

    def to_dict(self) -> Dict[str, Any]:
        """Convert a WrittenExam object into a dictionary."""

        data = self._base_dict()
        data.update(
            {
                "exam_date": self.exam_date,
                "duration_minutes": self.duration_minutes,
            }
        )
        return data


@dataclass
class WrittenAssignment(Assessment):
    """Concrete assessment class for written assignments.

    `due_date` is the general deadline for the assignment. `submission_date` is
    the date when the assignment was or will be submitted.
    """

    submission_date: str = ""
    word_limit: int = 3000

    @property
    def assessment_type(self) -> AssessmentType:
        """Return the assessment type for written assignments."""

        return AssessmentType.WRITTEN_ASSIGNMENT

    def to_dict(self) -> Dict[str, Any]:
        """Convert a WrittenAssignment object into a dictionary."""

        data = self._base_dict()
        data.update(
            {
                "submission_date": self.submission_date,
                "word_limit": self.word_limit,
            }
        )
        return data


def assessment_from_dict(data: Dict[str, Any]) -> Assessment:
    """Create the correct Assessment subclass from JSON data."""

    grade = Grade.from_dict(data["grade"]) if data.get("grade") else None
    common = {
        "assessment_id": data["assessment_id"],
        "title": data["title"],
        "due_date": data["due_date"],
        "status": _enum_from_value(AssessmentStatus, data["status"]),
        "attempt_number": int(data.get("attempt_number", 1)),
        "grade": grade,
    }

    assessment_type = data.get("assessment_type")
    if assessment_type == AssessmentType.WRITTEN_ASSIGNMENT.value:
        return WrittenAssignment(
            **common,
            submission_date=data.get("submission_date", ""),
            word_limit=int(data.get("word_limit", 3000)),
        )

    return WrittenExam(
        **common,
        exam_date=data.get("exam_date", ""),
        duration_minutes=int(data.get("duration_minutes", 90)),
    )


@dataclass
class StudyModule:
    """Represents one module in the study programme."""

    module_id: str
    title: str
    ects: int
    module_status: ModuleStatus
    assessments: List[Assessment] = field(default_factory=list)

    def current_grade(self) -> Optional[float]:
        """Return the first available grade value for the module, if present."""

        for assessment in self.assessments:
            if assessment.grade is not None:
                return assessment.grade.grade_value
        return None

    def assessment_status_text(self) -> str:
        """Return a short readable assessment-status summary for tables."""

        if not self.assessments:
            return "No assessment recorded"

        statuses = {assessment.status.value for assessment in self.assessments}
        if len(statuses) == 1:
            return next(iter(statuses))
        return ", ".join(sorted(statuses))

    def to_dict(self) -> Dict[str, Any]:
        """Convert the module into a JSON-serialisable dictionary."""

        return {
            "module_id": self.module_id,
            "title": self.title,
            "ects": self.ects,
            "module_status": self.module_status.value,
            "assessments": [assessment.to_dict() for assessment in self.assessments],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StudyModule":
        """Create a StudyModule object from a dictionary."""

        assessments = [assessment_from_dict(item) for item in data.get("assessments", [])]
        return cls(
            module_id=data["module_id"],
            title=data["title"],
            ects=int(data["ects"]),
            module_status=_enum_from_value(ModuleStatus, data["module_status"]),
            assessments=assessments,
        )


@dataclass
class Semester:
    """Represents one semester and the modules assigned to it."""

    semester_id: str
    semester_number: int
    academic_year: str
    status: SemesterStatus
    modules: List[StudyModule] = field(default_factory=list)

    def completed_ects(self) -> int:
        """Return ECTS from completed modules in this semester."""

        return sum(module.ects for module in self.modules if module.module_status == ModuleStatus.COMPLETED)

    def planned_ects(self) -> int:
        """Return all planned ECTS in this semester."""

        return sum(module.ects for module in self.modules)

    def to_dict(self) -> Dict[str, Any]:
        """Convert the semester into a JSON-serialisable dictionary."""

        return {
            "semester_id": self.semester_id,
            "semester_number": self.semester_number,
            "academic_year": self.academic_year,
            "status": self.status.value,
            "modules": [module.to_dict() for module in self.modules],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Semester":
        """Create a Semester object from a dictionary."""

        modules = [StudyModule.from_dict(item) for item in data.get("modules", [])]
        return cls(
            semester_id=data["semester_id"],
            semester_number=int(data["semester_number"]),
            academic_year=data["academic_year"],
            status=_enum_from_value(SemesterStatus, data["status"]),
            modules=modules,
        )


@dataclass
class StudyProgram:
    """Represents the study programme and its semester structure."""

    program_id: str
    program_name: str
    degree_type: DegreeType
    total_ects: int
    standard_duration_semesters: int
    semesters: List[Semester] = field(default_factory=list)

    def all_modules(self) -> List[StudyModule]:
        """Return all modules from all semesters in one flat list."""

        return [module for semester in self.semesters for module in semester.modules]

    def to_dict(self) -> Dict[str, Any]:
        """Convert the study programme into a JSON-serialisable dictionary."""

        return {
            "program_id": self.program_id,
            "program_name": self.program_name,
            "degree_type": self.degree_type.value,
            "total_ects": self.total_ects,
            "standard_duration_semesters": self.standard_duration_semesters,
            "semesters": [semester.to_dict() for semester in self.semesters],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StudyProgram":
        """Create a StudyProgram object from a dictionary."""

        semesters = [Semester.from_dict(item) for item in data.get("semesters", [])]
        return cls(
            program_id=data["program_id"],
            program_name=data["program_name"],
            degree_type=_enum_from_value(DegreeType, data["degree_type"]),
            total_ects=int(data["total_ects"]),
            standard_duration_semesters=int(data["standard_duration_semesters"]),
            semesters=semesters,
        )


@dataclass
class Student:
    """Represents the student whose study progress is monitored.

    The study start date and target duration make it possible to compare ECTS
    progress with elapsed study time. No enrolment number is stored because it
    is not needed for the dashboard calculations.
    """

    student_id: str
    full_name: str
    email: str
    study_start_date: str
    target_duration_years: int
    target_grade_average: float
    study_program: StudyProgram

    def to_dict(self) -> Dict[str, Any]:
        """Convert the student into a JSON-serialisable dictionary."""

        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "email": self.email,
            "study_start_date": self.study_start_date,
            "target_duration_years": self.target_duration_years,
            "target_grade_average": self.target_grade_average,
            "study_program": self.study_program.to_dict(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Student":
        """Create a Student object from a dictionary."""

        return cls(
            student_id=data["student_id"],
            full_name=data["full_name"],
            email=data["email"],
            study_start_date=data.get("study_start_date", "2025-01-01"),
            target_duration_years=int(
                data.get("target_duration_years", data.get("target_completion_years", 3))
            ),
            target_grade_average=float(data["target_grade_average"]),
            study_program=StudyProgram.from_dict(data["study_program"]),
        )
