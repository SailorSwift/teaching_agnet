# Attendance workflow

- Workbook: `<term folder>/Attendance/BMGT_240IS_Attendance_Sessions_2027Spring.xlsx`
- Class list: `<term folder>/Syllabus/202730_35610_classlist.xlsx`. If it is missing,
  look in Downloads and Documents by CRN 35610. Ignore `~$` lock files.

## Protect recorded attendance
`build_attendance.py` makes a BLANK workbook. Use it only to create the workbook
before marks are recorded. It refuses to replace a workbook that has marks. If it
refuses, do not delete, move or rename the workbook to get around it.

Once marks exist, edit the workbook itself with openpyxl, after copying it to
`Attendance/archive/` with the date:
- **Record a day:** fill only that session's column.
- **Student added:** add a row, copying the formulas and formatting.
- **Student dropped:** set Status to `Dropped`. Keep the row and its marks.

Show the user the names and session affected, and wait for a yes, before saving.

## Layout
Sheet `Attendance`: GID, First Name, Last Name, MI, Class Code, Status, Note,
S01 to S30 (columns H to AK), Present, Missed. Sheet `Info & Calendar`: course
facts and the session map.
- Mark `P` for present and `A` for absent.
- A blank cell is not counted at all, neither present nor missed.
- `Present =COUNTIF(H2:AK2,"P")`, `Missed =COUNTA(H2:AK2)-AL2`, one pair per row.
- GID is a negative integer without its leading 0 (03311414 becomes -3311414).
- Class codes: JR, SR, SO, FR, GR. Rows are sorted by first name.
- There is no Bonus column, because attendance is not graded.

Totals show as empty until the file is opened once in a spreadsheet app.

## Build the blank workbook
First confirm the dates at the top of `scripts/build_attendance.py` match the facts
file. If they differ, stop and tell the user. Then, from the skill folder:

```bash
if python -c "import openpyxl" 2>/dev/null; then PY=python;
elif command -v hermes >/dev/null 2>&1; then PY="$(hermes pm environment documents --extra documents)";
else PY="$HOME/.cache/hermes-docs-venv/bin/python"; fi
"$PY" scripts/build_attendance.py
```

The default paths are correct for this term. To use others, add `--classlist` and `--out`.

## Check
Reopen the workbook and confirm one row per student on the class list, 30 session
columns, and a Present and Missed formula in every row.
