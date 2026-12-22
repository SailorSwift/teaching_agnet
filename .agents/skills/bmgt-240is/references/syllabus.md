# Syllabus workflow

Files are in `<term folder>/Syllabus/`. The facts file gives the output name; the
syllabus is `<Output name>.html` (the editable source) and `<Output name>.pdf`.
Do not open class lists or attendance. The syllabus needs no student records.

For wording and layout, use the current syllabus HTML. For a new term with no HTML
yet, you may open last term's syllabus PDF for layout and policy wording only,
never for facts.

## Check only
If the user asks to check, run the checks below and report. Change nothing.

## Update an existing syllabus
1. Read the facts file and the current HTML.
2. Tell the user which facts will change, old value and new value.
3. Copy the current HTML and PDF into `archive/`, adding today's date to the names.
4. Edit only the affected parts of the HTML. Check for the same fact elsewhere in
   the document. Leave all other wording exactly as it is.
5. Print, check and report.

## Build a new syllabus
1. If a syllabus with the output name already exists, use the update steps instead.
2. Read the facts file and registrar files. Settle every ASK item it needs.
3. Write the HTML: Letter size, about 0.9in margins, serif body, tables for weights
   and schedule.
4. Print, check and report.

## Section order
1. Header: school, course, term/section/CRN, meeting times, room, term dates,
   instructor, office hours, platforms
2. MSU email notice
3. Course description: catalog quote plus a plain-language paragraph
4. Learning objectives: the 8 official catalog outcomes, word for word
5. Materials, and how the course runs
6. Grading: weights table, then grade scale
7. Details matching the weights: Exams, Projects, Assignments and Quizzes
8. Course schedule: sessions by unit, no due dates (those live in Canvas/MindTap)
9. Important dates: this term's registrar deadlines
10. Core Perspective: Inquiry, Social Sciences (IS)
11. Policies: attendance, devices, AI, integrity, accommodations, Title IX, basic needs
12. How to do well, and footer

Write the attendance policy to match the facts file. Never carry over an attendance
weight, points or bonus from an earlier term.

## Print
```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="<out.pdf>" "<syllabus.html>"
```
macOS may print harmless `task_policy_set` errors. Confirm the PDF exists and is
newer than the HTML.

## Check
1. From the skill folder, run:
   `python3 scripts/check_syllabus.py "<facts file>" "<syllabus.html>"`
   Fix every FAIL and rerun, reprinting the PDF if the HTML changed. Read each
   REVIEW line and judge it yourself.
2. A script PASS is not a full check: it only verifies term, section, CRN, room,
   session count, weights sum and banned text. By hand, compare the facts file's
   registrar deadlines with the Important Dates table, its Dates and Holiday lines
   with the schedule text, and every open item with the syllabus's wording; report
   gaps as findings and change nothing on a check-only job. If the facts file is
   newer than the HTML, it gained content after the last build — re-verify every
   section, not just the script's list.
3. Read the PDF — extract text and render pages to PNGs with the pdf skill's
   scripts/pdf_page_image.py — and confirm the header, weights table, important
   dates and open items, and that no table is cut off.
4. Never report success while a FAIL remains.
