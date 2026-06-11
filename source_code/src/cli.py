"""
Command-line interface for the Study Progress Dashboard prototype.

The CLI keeps the prototype simple and easy to test. The tutor can run a demo
command that prints the dashboard and generates the chart files automatically.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable

from .dashboard import DashboardRenderer
from .enums import ModuleStatus
from .repository import StudyDataRepository
from .services import DashboardService


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_FILE = PROJECT_ROOT / "data" / "amirah_dashboard_data.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "output"


def _print_paths(paths: Iterable[Path]) -> None:
    """Print generated file paths in a readable way."""

    for path in paths:
        print(f"Created: {path}")


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""

    parser = argparse.ArgumentParser(
        description="Study Progress Dashboard prototype for Amirah."
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DEFAULT_DATA_FILE,
        help="Path to the JSON data file. Default: data/amirah_dashboard_data.json",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory where charts and reports are generated. Default: output/",
    )
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Print summary/table and generate all output files. This is the easiest tutor test command.",
    )
    parser.add_argument("--summary", action="store_true", help="Print the dashboard summary.")
    parser.add_argument("--table", action="store_true", help="Print the module table.")
    parser.add_argument(
        "--module-details",
        metavar="MODULE",
        help="Show assessment dates, grade and feedback for one module title.",
    )
    parser.add_argument("--charts", action="store_true", help="Generate dashboard chart images.")
    parser.add_argument("--report", action="store_true", help="Export a dashboard text report.")
    parser.add_argument(
        "--set-status",
        nargs=2,
        metavar=("MODULE", "STATUS"),
        help="Update one module status by title. STATUS must be: Completed, In Progress, or Not Started.",
    )
    parser.add_argument(
        "--add-module",
        nargs=4,
        metavar=("SEMESTER", "TITLE", "ECTS", "STATUS"),
        help="Add a module to a semester, for example: --add-module 5 \"Cloud Computing\" 12 \"Not Started\".",
    )
    parser.add_argument(
        "--set-grade",
        nargs=2,
        metavar=("MODULE", "GRADE"),
        help="Enter or update a module grade by title, for example: --set-grade \"Software Engineering\" 1.7.",
    )
    parser.add_argument(
        "--feedback",
        default="",
        help="Optional feedback text used together with --set-grade.",
    )
    parser.add_argument(
        "--graded-date",
        default=None,
        help="Optional grade date in YYYY-MM-DD format used together with --set-grade.",
    )
    return parser


def _parse_module_status(status_value: str) -> ModuleStatus:
    """Return a ModuleStatus from user input or stop with a clear message."""

    try:
        return ModuleStatus(status_value)
    except ValueError:
        valid_values = ", ".join(status.value for status in ModuleStatus)
        raise SystemExit(f"Invalid status. Use one of: {valid_values}")


def main() -> None:
    """Entry point used by main.py."""

    parser = create_parser()
    args = parser.parse_args()

    # If the user runs only `python main.py`, run the demo automatically.
    has_command = any(
        [
            args.demo,
            args.summary,
            args.table,
            args.module_details,
            args.charts,
            args.report,
            args.set_status,
            args.add_module,
            args.set_grade,
        ]
    )
    if not has_command:
        args.demo = True

    repository = StudyDataRepository(args.data)
    student = repository.load_student()
    service = DashboardService(student)
    renderer = DashboardRenderer(service, args.output)

    if args.add_module:
        semester_text, title, ects_text, status_value = args.add_module
        try:
            semester_number = int(semester_text)
            ects = int(ects_text)
        except ValueError:
            raise SystemExit("Semester and ECTS must be whole numbers.")

        module = service.add_module_to_semester(
            semester_number=semester_number,
            title=title,
            ects=ects,
            status=_parse_module_status(status_value),
        )
        repository.save_student(student)
        print(
            f"Added module '{module.title}' with {module.ects} ECTS "
            f"to semester {semester_number}."
        )

    if args.set_status:
        module_lookup, status_value = args.set_status
        updated = renderer.update_module_status(module_lookup, _parse_module_status(status_value))
        if not updated:
            raise SystemExit(f"No module found for: {module_lookup}")
        repository.save_student(student)
        print(f"Updated module '{module_lookup}' to status '{status_value}'.")

    if args.set_grade:
        module_lookup, grade_text = args.set_grade
        try:
            grade_value = float(grade_text)
        except ValueError:
            raise SystemExit("Grade must be a number, for example 1.7 or 2.3.")

        updated = service.set_module_grade(
            module_lookup=module_lookup,
            grade_value=grade_value,
            feedback=args.feedback,
            graded_date=args.graded_date,
        )
        if not updated:
            raise SystemExit(f"No module found for: {module_lookup}")
        repository.save_student(student)
        print(f"Saved grade {grade_value} for module '{module_lookup}'.")

    if args.module_details:
        print(renderer.render_module_detail_text(args.module_details))

    if args.demo or args.summary:
        print(renderer.render_summary_text())

    if args.demo or args.table:
        print(renderer.render_module_table_text())

    if args.demo or args.charts:
        _print_paths(renderer.create_all_charts())

    if args.demo or args.report:
        _print_paths([renderer.export_text_report()])
