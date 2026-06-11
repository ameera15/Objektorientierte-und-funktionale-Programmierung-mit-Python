"""
Presentation layer for the Study Progress Dashboard.

This module produces readable console output, a text report and chart images.
The graphical output is intentionally file-based so the tutor can test the
program without a complex graphical user interface.
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import matplotlib.pyplot as plt

from .enums import ModuleStatus
from .models import WrittenAssignment, WrittenExam
from .services import DashboardService


class DashboardRenderer:
    """Renders dashboard information for the command line and chart files."""

    def __init__(self, service: DashboardService, output_dir: Path):
        """Store service and output directory used by rendering methods."""

        self.service = service
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def render_summary_text(self) -> str:
        """Return a formatted dashboard summary for the console."""

        summary = self.service.dashboard_summary()
        average = summary["current_grade_average"]
        average_text = "Not available" if average is None else str(average)
        lines = [
            "=" * 72,
            "STUDY PROGRESS DASHBOARD",
            "=" * 72,
            f"Student: {summary['student_name']}",
            f"Study programme: {summary['degree_type']} {summary['study_program']}",
            f"Study start date: {summary['study_start_date']}",
            f"Target completion date: {summary['target_completion_date']}",
            f"Target grade average: {summary['target_grade_average']}",
            "-" * 72,
            (
                "Study time used: "
                f"{summary['study_time_used_percentage']}% "
                f"({summary['elapsed_study_months']} of "
                f"{summary['target_duration_months']} months)"
            ),
            f"ECTS completion: {summary['completion_percentage']}%",
            f"Current grade average: {average_text}",
            f"Completed modules: {summary['completed_modules']} / {summary['total_modules']}",
            f"Pending assessments: {summary['pending_assessments']}",
            f"Grade interpretation: {summary['grade_status']}",
            "=" * 72,
        ]
        return "\n".join(lines)

    def render_module_table_text(self) -> str:
        """Return a simple text table with all module details."""

        headers = ["Module", "ECTS", "Status", "Grade", "Assessment Status"]
        rows: List[List[str]] = []
        for module in self.service.modules:
            grade = module.current_grade()
            rows.append(
                [
                    module.title,
                    str(module.ects),
                    module.module_status.value,
                    "-" if grade is None else str(grade),
                    module.assessment_status_text(),
                ]
            )

        column_widths = [
            max(len(str(row[index])) for row in [headers] + rows) for index in range(len(headers))
        ]
        separator = "+" + "+".join("-" * (width + 2) for width in column_widths) + "+"

        def format_row(row: List[str]) -> str:
            return "|" + "|".join(
                f" {str(value).ljust(column_widths[index])} " for index, value in enumerate(row)
            ) + "|"

        table_lines = [separator, format_row(headers), separator]
        table_lines.extend(format_row(row) for row in rows)
        table_lines.append(separator)
        return "\n".join(table_lines)

    def render_module_detail_text(self, module_lookup: str) -> str:
        """Return a detailed module view with assessment dates and feedback."""

        module = self.service.find_module(module_lookup)
        if module is None:
            return f"No module found for: {module_lookup}"

        lines = [
            "=" * 72,
            f"MODULE DETAILS: {module.title}",
            "=" * 72,
            f"ECTS: {module.ects}",
            f"Status: {module.module_status.value}",
            f"Current grade: {module.current_grade() if module.current_grade() is not None else '-'}",
        ]

        if not module.assessments:
            lines.append("Assessments: No assessment recorded")
            return "\n".join(lines)

        lines.append("Assessments:")
        for assessment in module.assessments:
            lines.extend(
                [
                    f"- {assessment.title}",
                    f"  Type: {assessment.assessment_type.value}",
                    f"  Status: {assessment.status.value}",
                    f"  Due date: {assessment.due_date or '-'}",
                ]
            )
            if isinstance(assessment, WrittenExam):
                lines.append(f"  Exam date: {assessment.exam_date or '-'}")
            if isinstance(assessment, WrittenAssignment):
                lines.append(f"  Submission date: {assessment.submission_date or '-'}")

            if assessment.grade is None:
                lines.append("  Grade: -")
                continue

            feedback = assessment.grade.feedback or "No feedback recorded"
            lines.extend(
                [
                    f"  Grade: {assessment.grade.grade_value}",
                    f"  Passed: {'Yes' if assessment.passed else 'No'}",
                    f"  Graded date: {assessment.grade.graded_date or '-'}",
                    f"  Feedback: {feedback}",
                ]
            )

        return "\n".join(lines)

    def create_ects_progress_chart(self) -> Path:
        """Create a horizontal bar chart for ECTS completion."""

        completed = self.service.completed_ects()
        total = self.service.total_ects()
        remaining = max(total - completed, 0)

        fig, ax = plt.subplots(figsize=(8, 2.2))
        ax.barh(["ECTS"], [completed], label="Completed")
        ax.barh(["ECTS"], [remaining], left=[completed], label="Remaining")
        ax.set_xlim(0, total)
        ax.set_xlabel("ECTS")
        ax.set_title("ECTS Completion Progress")
        ax.legend(loc="lower right")
        ax.text(completed / 2, 0, f"{completed}/{total} ECTS", ha="center", va="center")
        fig.tight_layout()

        path = self.output_dir / "ects_completion_progress.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def create_module_status_chart(self) -> Path:
        """Create a pie chart showing module status distribution."""

        distribution = self.service.module_status_distribution()
        labels = list(distribution.keys())
        values = list(distribution.values())

        fig, ax = plt.subplots(figsize=(5, 5))
        ax.pie(values, labels=labels, autopct="%1.0f%%", startangle=90)
        ax.set_title("Module Status Overview")
        fig.tight_layout()

        path = self.output_dir / "module_status_overview.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def create_ects_by_semester_chart(self) -> Path:
        """Create a grouped bar chart for planned and completed ECTS per semester."""

        semester_data = self.service.ects_by_semester()
        semesters = [str(item["semester"]) for item in semester_data]
        planned = [item["planned_ects"] for item in semester_data]
        completed = [item["completed_ects"] for item in semester_data]
        x_positions = range(len(semesters))
        width = 0.35

        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.bar([x - width / 2 for x in x_positions], completed, width, label="Completed ECTS")
        ax.bar([x + width / 2 for x in x_positions], planned, width, label="Planned ECTS")
        ax.set_xticks(list(x_positions))
        ax.set_xticklabels(semesters)
        ax.set_xlabel("Semester")
        ax.set_ylabel("ECTS")
        ax.set_title("ECTS Progress by Semester")
        ax.legend()
        fig.tight_layout()

        path = self.output_dir / "ects_by_semester.png"
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def create_all_charts(self) -> List[Path]:
        """Create all dashboard chart images and return their paths."""

        return [
            self.create_ects_progress_chart(),
            self.create_module_status_chart(),
            self.create_ects_by_semester_chart(),
        ]

    def export_text_report(self) -> Path:
        """Export dashboard summary and module table into a text report."""

        report_path = self.output_dir / "dashboard_report.txt"
        report_text = self.render_summary_text() + "\n\n" + self.render_module_table_text()
        report_path.write_text(report_text, encoding="utf-8")
        return report_path

    def update_module_status(self, module_id: str, new_status: ModuleStatus) -> bool:
        """Update the status of a module in memory.

        The repository layer must save the student object afterwards to persist
        the change. This method returns False if the module id does not exist.
        """

        return self.service.update_module_status(module_id, new_status)
