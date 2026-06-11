# Study Progress Dashboard Prototype

**Student:** Amira Sahraoui      
**University:** IU International University of Applied Sciences  
**Course:** Object-Oriented and Functional Programming with Python  
**Submission type:** Python command-line prototype

## Project Overview

This project is a Python prototype for a Study Progress Dashboard. It models a student's Computer Science study programme and provides a simple command-line dashboard for checking study progress, grades, assessment status and study-time progress.

The dashboard shows:

- study start date and planned completion date,
- study time used as months and percentage,
- ECTS completion percentage,
- current weighted grade average,
- completed and open modules,
- pending assessments,
- module status distribution,
- planned and completed ECTS by semester.

When the program is executed, it prints a dashboard summary, prints a module table and generates chart/report files in the `output` folder.

## Object-Oriented Concepts Used

The project demonstrates the following object-oriented programming concepts:

- **Classes:** `Student`, `StudyProgram`, `Semester`, `StudyModule`, `Grade`, `Assessment`, `WrittenExam`, `WrittenAssignment`.
- **Abstraction:** `Assessment` is an abstract base class for different assessment types.
- **Inheritance:** `WrittenExam` and `WrittenAssignment` inherit from `Assessment` because they have different date fields.
- **Composition:** `StudyProgram` contains `Semester` objects.
- **Aggregation:** `Semester` groups multiple `StudyModule` objects.
- **Association:** `Student` references one `StudyProgram`.
- **Encapsulation:** dashboard calculations and data-entry updates are handled by `DashboardService`, while JSON loading and saving are handled by `StudyDataRepository`.
- **Enumerations:** `DegreeType`, `ModuleStatus`, `SemesterStatus`, `AssessmentStatus` and `AssessmentType` keep important values consistent.
- **Derived property:** `Grade.passed` is calculated from the grade value instead of being stored manually.

The project also includes small functional-programming examples, such as using `filter`, `map` and `reduce` in service-layer calculations.

## Project Structure

```text
source_code/
├── data/
│   └── amirah_dashboard_data.json
├── output/
│   ├── dashboard_report.txt
│   ├── ects_by_semester.png
│   ├── ects_completion_progress.png
│   └── module_status_overview.png
├── src/
│   ├── __init__.py
│   ├── cli.py
│   ├── dashboard.py
│   ├── enums.py
│   ├── models.py
│   ├── repository.py
│   └── services.py
├── tests/
│   └── test_dashboard_service.py
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- `matplotlib`

Dependencies are listed in `requirements.txt`.

## Installation

Run the commands from the `source_code` folder.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### macOS / Linux Terminal

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Using `python -m pip` ensures that packages are installed for the same Python interpreter used to run the project.

## Run Commands

Run the full dashboard demo:

```bash
python main.py
```

The same demo can also be started with:

```bash
python main.py --demo
```

Print only selected dashboard output:

```bash
python main.py --summary
python main.py --table
python main.py --module-details "Object-Oriented Programming"
python main.py --charts
python main.py --report
```

## CLI Data Entry

The prototype stores data in `data/amirah_dashboard_data.json`. These commands update the JSON file.

Add a new module:

```bash
python main.py --add-module 5 "Cloud Computing" 12 "Not Started"
```

Update a module status:

```bash
python main.py --set-status "Software Engineering" "Completed"
```

Enter or update a grade:

```bash
python main.py --set-grade "Software Engineering" 1.7 --feedback "Clear structure and strong practical examples." --graded-date 2026-07-05
```

Allowed module status values are `Completed`, `In Progress` and `Not Started`.

## Test Command

Run the unit tests from the `source_code` folder:

```bash
python -m unittest discover tests
```

The tests check the main service calculations, study-time progress, derived pass/fail logic and JSON save/load.

## Generated Output Files

After running `python main.py`, the `output` folder should contain:

- `ects_completion_progress.png`
- `module_status_overview.png`
- `ects_by_semester.png`
- `dashboard_report.txt`

The PNG files show the generated charts. The text file contains the dashboard summary and module table.

## Tutor Feedback Response

This version addresses the feedback as follows:

- Adds `study_start_date`, `target_duration_years`, elapsed months and study-time percentage.
- Replaces the redundant dashboard line `Completed ECTS / Total ECTS` with `Study time used`.
- Adds CLI commands for adding modules, updating module status and entering grades.
- Uses `DegreeType` and `AssessmentType` enums.
- Keeps exam and assignment inheritance because each subclass has a different specific date field.
- Derives `passed` from the grade instead of storing it manually.
- Displays grade feedback in the module detail view.
- Clarifies `due_date`, `exam_date` and `submission_date` in the model docstrings.
- Removes enrolment number from the data model because it is not needed for dashboard calculations.

## GitHub Submission Note

For the IU submission, upload the complete project folder to GitHub, including:

- source code in `src/`,
- sample JSON data in `data/`,
- unit tests in `tests/`,
- `main.py`,
- `requirements.txt`,
- this `README.md`,
- generated output files in `output/`.

Before submitting the GitHub repository link, run:

```bash
python main.py
python -m unittest discover tests
```

Confirm that all tests pass and that the `output` folder contains the three PNG chart files and the dashboard report text file.
