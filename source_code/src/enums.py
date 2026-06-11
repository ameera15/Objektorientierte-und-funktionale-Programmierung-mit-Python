"""
Enumeration classes used in the Study Progress Dashboard.

The enum values keep the status names consistent across the whole prototype.
This is useful because the dashboard calculations depend on clear categories
such as "Completed", "In Progress" and "Pending".
"""

from enum import Enum


class SemesterStatus(Enum):
    """Possible lifecycle states of a semester."""

    PLANNED = "Planned"
    ACTIVE = "Active"
    COMPLETED = "Completed"


class DegreeType(Enum):
    """Supported degree types for the study programme."""

    BACHELOR_OF_SCIENCE = "Bachelor of Science"
    BACHELOR_OF_ARTS = "Bachelor of Arts"
    MASTER_OF_SCIENCE = "Master of Science"
    MASTER_OF_ARTS = "Master of Arts"


class ModuleStatus(Enum):
    """Possible lifecycle states of a study module."""

    NOT_STARTED = "Not Started"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"


class AssessmentStatus(Enum):
    """Possible states of an assessment."""

    PLANNED = "Planned"
    SUBMITTED = "Submitted"
    PASSED = "Passed"
    FAILED = "Failed"


class AssessmentType(Enum):
    """Supported assessment types in the prototype."""

    WRITTEN_EXAM = "Written Exam"
    WRITTEN_ASSIGNMENT = "Written Assignment"
