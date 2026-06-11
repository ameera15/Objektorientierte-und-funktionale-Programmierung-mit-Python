"""
Repository layer for loading and saving dashboard data.

For this academic prototype, JSON is used instead of a database. This keeps the
prototype simple, easy to inspect and easy to run on another computer.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from .models import Student


class StudyDataRepository:
    """Handles persistence of the Study Progress Dashboard data."""

    def __init__(self, data_file: Path):
        """Store the path to the JSON file used by the repository."""

        self.data_file = data_file

    def load_student(self) -> Student:
        """Load the student object graph from the configured JSON file."""

        if not self.data_file.exists():
            raise FileNotFoundError(
                f"The data file was not found: {self.data_file}. "
                "Please check the path or use the provided sample data file."
            )

        with self.data_file.open("r", encoding="utf-8") as file:
            raw_data: Dict[str, Any] = json.load(file)
        return Student.from_dict(raw_data["student"])

    def save_student(self, student: Student) -> None:
        """Save the student object graph to the configured JSON file."""

        self.data_file.parent.mkdir(parents=True, exist_ok=True)
        with self.data_file.open("w", encoding="utf-8") as file:
            json.dump({"student": student.to_dict()}, file, indent=2, ensure_ascii=False)
