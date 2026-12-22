#!/usr/bin/env python3
"""Build / update the BMGT 240IS 2027 Spring attendance workbook from a registrar
class list. 2027 Spring ONLY — no Fall 2026 inputs.

Two sheets are written:
  * Attendance      — GID, First, Last, MI, Class Code, Status, Note, S01..S30,
                     Present, Missed (live formulas).
  * Info & Calendar — course facts + the full session map.

Spring 2027: attendance is NOT graded (no weight, no bonus; user decision
2026-12-21). So the grid has Present/Missed counts only (no Bonus column).

Session map is computed from the constants below (edit if the calendar changes):
  start 2027-01-12, end 2027-04-29, meeting days Tue/Thu,
  no-class {2027-03-16, 2027-03-18} (Spring Break).
"""
import argparse, os, re, shutil, sys
from datetime import date, datetime, timedelta
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# ---------- 2027 Spring parameters (edit if the calendar changes) ----------
START = date(2027, 1, 12)            # first class (Tue)
END   = date(2027, 4, 29)            # last regular class (Thu), before finals week May 3-6
MEET_DAYS = (1, 3)                   # Monday=0 ... Tue=1, Thu=3
NO_CLASS = {date(2027, 3, 16), date(2027, 3, 18)}   # Spring Break: no classes Mar 15-19

CODE = {'Junior': 'JR', 'Senior': 'SR', 'Sophomore': 'SO',
        'Freshman': 'FR', 'Graduate': 'GR'}


def session_map():
    out, d = [], START
    while d <= END:
        if d.weekday() in MEET_DAYS and d not in NO_CLASS:
            out.append(d)
        d += timedelta(days=1)
    return out   # -> 30 sessions, S01 01/12 .. S30 04/29


def parse_students(classlist):
    wb_in = openpyxl.load_workbook(classlist, data_only=True)
    ws = wb_in['Class List Summary']
    students = []
    for r in range(16, ws.max_row + 1):
        name = ws.cell(r, 1).value
        if not isinstance(name, str) or ',' not in name:
            continue
        last, first_part = name.split(',', 1)
        last, first_part = last.strip(), first_part.strip()
        toks = first_part.split()
        first = toks[0].rstrip('.')
        mi = ''
        if len(toks) > 1:
            m = re.match(r'^([A-Za-z])\.$', toks[-1])
            if m:
                mi = m.group(1).upper()
        cc = CODE.get((ws.cell(r, 8).value or '').strip(), '')
        gid = str(ws.cell(r, 2).value)
        gid_int = int(''.join(c for c in gid if c.isdigit())) * -1 if gid.lstrip('-').isdigit() else gid
        students.append({'last': last, 'first': first, 'mi': mi, 'cc': cc, 'gid': gid_int})
    students.sort(key=lambda s: (s['first'].lower(), s['last'].lower()))
    return students


def protect_existing(out):
    """Never overwrite recorded attendance; back up a blank workbook first."""
    if not os.path.exists(out):
        return
    wb_old = openpyxl.load_workbook(out)
    if 'Attendance' not in wb_old.sheetnames:
        sys.exit(f"STOPPED: {out} exists but has no 'Attendance' sheet. Nothing was changed.")
    ws_old = wb_old['Attendance']
    cols = [c.column for c in ws_old[1] if re.match(r'S\d\d\b', str(c.value or ''))]
    marks = sum(1 for r in range(2, ws_old.max_row + 1) for c in cols
                if str(ws_old.cell(r, c).value or '').strip())
    if marks or not cols:
        sys.exit(f'STOPPED: {out} already has {marks} attendance marks, or its layout is '
                 'not recognized. Nothing was changed. Edit that workbook instead, or use '
                 '--out with a new file name.')
    folder = os.path.join(os.path.dirname(os.path.abspath(out)), 'archive')
    os.makedirs(folder, exist_ok=True)
    stem, ext = os.path.splitext(os.path.basename(out))
    copy = os.path.join(folder, f"{stem}_{datetime.now():%Y-%m-%d_%H%M%S}{ext}")
    shutil.copy2(out, copy)
    print(f'backed up the blank workbook to {copy}')


def build(classlist, out):
    protect_existing(out)
    sess = session_map()
    students = parse_students(classlist)
    n = len(students)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Attendance'

    thin = Side(style='thin', color='BFBFBF')
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_fill = PatternFill('solid', fgColor='1B3B6F')
    hdr_font = Font(bold=True, color='FFFFFF', size=11)
    sec_fill = PatternFill('solid', fgColor='D9E1F2')
    green_fill = PatternFill('solid', fgColor='375623')
    center = Alignment(horizontal='center', vertical='center')

    NCOLS_ID = 7
    id_headers = ['GID', 'First Name', 'Last Name', 'MI', 'Class Code', 'Status', 'Note']
    summary_headers = ['Present', 'Missed']   # Spring 2027: no Bonus (attendance is not graded)

    first_sess = NCOLS_ID + 1                 # H = 8
    last_sess = NCOLS_ID + len(sess)          # H..AK (30 cols) = col 37
    present_col = last_sess + 1               # AL = 38
    missed_col = present_col + 1              # AM = 39

    for c, h in enumerate(id_headers, 1):
        cell = ws.cell(1, c, h); cell.fill = hdr_fill; cell.font = hdr_font
        cell.alignment = center; cell.border = border
    for i, s in enumerate(sess):
        cell = ws.cell(1, first_sess + i, f"S{i+1:02d} {s.strftime('%m/%d')}")
        cell.fill = hdr_fill; cell.font = hdr_font; cell.alignment = center; cell.border = border
    for h, c in zip(summary_headers, [present_col, missed_col]):
        cell = ws.cell(1, c, h); cell.fill = green_fill; cell.font = hdr_font
        cell.alignment = center; cell.border = border

    first_data = 2
    for i, st in enumerate(students):
        r = first_data + i
        ws.cell(r, 1, st['gid']); ws.cell(r, 2, st['first']); ws.cell(r, 3, st['last'])
        ws.cell(r, 4, st['mi']); ws.cell(r, 5, st['cc']); ws.cell(r, 6, 'Active'); ws.cell(r, 7, '')
        for c in range(1, NCOLS_ID + 1):
            cell = ws.cell(r, c); cell.border = border; cell.alignment = Alignment(vertical='center')
        for c in range(first_sess, last_sess + 1):
            cell = ws.cell(r, c); cell.border = border; cell.alignment = center
        sref = f"{get_column_letter(first_sess)}{r}:{get_column_letter(last_sess)}{r}"
        pL = get_column_letter(present_col)
        ws.cell(r, present_col, f'=COUNTIF({sref},"P")')
        ws.cell(r, missed_col, f'=COUNTA({sref})-{pL}{r}')
        for c in (present_col, missed_col):
            cell = ws.cell(r, c); cell.border = border; cell.alignment = center; cell.fill = sec_fill

    last_data = first_data + n - 1
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 12
    ws.column_dimensions['C'].width = 16
    ws.column_dimensions['D'].width = 5
    ws.column_dimensions['E'].width = 10
    ws.column_dimensions['F'].width = 9
    ws.column_dimensions['G'].width = 14
    for c in range(first_sess, last_sess + 1):
        ws.column_dimensions[get_column_letter(c)].width = 7
    for c in (present_col, missed_col):
        ws.column_dimensions[get_column_letter(c)].width = 8
    ws.freeze_panes = ws.cell(2, first_sess)          # H2
    ws.auto_filter.ref = f"A1:{get_column_letter(missed_col)}{last_data}"
    wb.calculation.fullCalcOnLoad = True

    # ---------- Info & Calendar sheet ----------
    ws2 = wb.create_sheet('Info & Calendar')
    ws2.column_dimensions['A'].width = 34
    ws2.column_dimensions['B'].width = 72
    title = ws2.cell(1, 1, 'BMGT 240IS 005 — Spring 2027 Attendance')
    title.font = Font(bold=True, size=14)
    rows = [
        ('Course', 'Business Analytics — BMGT 240IS 005 (Section 005)'),
        ('Term', '2027 Spring Semester (202730)'),
        ('CRN', '35610'),
        ('Campus', 'MSU-Bozeman'),
        ('Method', 'Face to Face, Lecture'),
        ('Credit Hours', '3'),
        ('Classes begin', 'Tuesday, January 12, 2027'),
        ('Last class (pre-finals)', 'Thursday, April 29, 2027 (S30)'),
        ('Finals week', 'May 3 – 6, 2027'),
        ('Last day of finals', 'Thursday, May 6, 2027'),
        ('Enrollment', '28 of 28 (wait list 2)'),
        ('Meeting days', 'Tuesday & Thursday (T/R) — CONFIRMED 2026-12-21 (instructor)'),
        ('Meeting time', '09:25 – 10:40 AM'),
        ('Room', 'ABB 234 (Lecture)'),
        ('Sessions', '30 (S01–S30); 2 removed for Spring Break (Mar 16 & 18)'),
        ('', ''),
        ('HOLIDAYS / NO-CLASS DAYS', ''),
        ('Martin Luther King Jr. Day', 'Monday, January 18 (no classes)'),
        ('Presidents Day', 'Monday, February 15 (no classes)'),
        ('Spring Break', 'March 15–19 (no classes) — 2 sessions skipped: Tue 3/16 & Thu 3/18'),
        ('University Day', 'Friday, March 26 (no classes)'),
        ('Registrar deadlines',
         'Self-add Jan 19; add/drop via instructor & self-drop Jan 26; '
         'drop no-W & confirm bill Feb 2; last drop W Apr 14'),
        ('', ''),
        ('NOTES', ''),
        ('Attendance', 'Not graded — no weight, no bonus in Spring 2027 (user decision 2026-12-21)'),
        ('Present/Missed', 'Live formulas: Present=COUNTIF(range,"P"); Missed=COUNTA(range)-Present'),
        ('Source of truth', 'BMGT240IS/BMGT240IS_2027SPRING/Syllabus/course-facts.md'),
    ]
    r = 3
    for a, b in rows:
        ws2.cell(r, 1, a).font = Font(bold=True) if a else None
        ws2.cell(r, 2, b)
        r += 1
    r += 1
    ws2.cell(r, 1, 'SESSION MAP').font = Font(bold=True, size=12); r += 1
    ws2.cell(r, 1, 'Session').font = Font(bold=True)
    ws2.cell(r, 2, 'Date').font = Font(bold=True); r += 1
    for i, s in enumerate(sess, 1):
        ws2.cell(r, 1, f"S{i:02d}").border = border
        ws2.cell(r, 2, s.strftime('%a %b %d, %Y')).border = border
        r += 1

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    wb.save(out)
    return n, len(sess)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description='Build BMGT 240IS 2027 Spring attendance sheet')
    ap.add_argument('--classlist', default='/Users/xuyingswift/Documents/teaching_agnet/repos/BMGT240IS_2027SPRING/Syllabus/202730_35610_classlist.xlsx')
    ap.add_argument('--out',
                    default='/Users/xuyingswift/Documents/teaching_agnet/repos/BMGT240IS_2027SPRING/Attendance/BMGT_240IS_Attendance_Sessions_2027Spring.xlsx')
    a = ap.parse_args()
    n, s = build(a.classlist, a.out)
    print(f'wrote {a.out}: {n} students, {s} sessions')
