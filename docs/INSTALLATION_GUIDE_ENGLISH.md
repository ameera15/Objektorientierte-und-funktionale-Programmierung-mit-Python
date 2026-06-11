# Installation Guide – Study Progress Dashboard Prototype

**Student:** Amirah  
**Course:** Object-Oriented and Functional Programming with Python (DLBDSOOFPP01_D)  
**GitHub repository:** `PASTE_GITHUB_LINK_HERE`

## 1. Required Software

The prototype was developed with Python 3.10+ and Visual Studio Code. The only external Python library required is `matplotlib`, which is listed in `requirements.txt`.

## 2. Installation on Windows

1. Download or clone the GitHub repository.
2. Open the project folder `source_code` in Visual Studio Code.
3. Open the VS Code terminal and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## 3. Installation on macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

## 4. Expected Result

After running `python main.py`, the command line shows the dashboard summary and module table. The summary includes the study start date, target completion date, study time used, ECTS completion, grade average and pending assessments. The program also creates the following files in the `output` folder:

- `ects_completion_progress.png`
- `module_status_overview.png`
- `ects_by_semester.png`
- `dashboard_report.txt`

## 5. Test Command

```bash
python -m unittest discover tests
```

The tests check the central dashboard calculations such as completed ECTS, completion percentage, weighted grade average, time progress, derived pass/fail logic, JSON save/load and pending assessments.

## 6. Data Entry Commands

The prototype saves updates to the JSON file in the `data` folder.

```bash
python main.py --add-module 5 "Cloud Computing" 12 "Not Started"
python main.py --set-status "Software Engineering" "Completed"
python main.py --set-grade "Software Engineering" 1.7 --feedback "Clear structure." --graded-date 2026-07-05
python main.py --module-details "Software Engineering"
```
