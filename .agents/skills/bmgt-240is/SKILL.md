---
name: bmgt-240is
description: Use for BMGT 240IS syllabus, attendance, dates, grading.
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [bmgt-240is, teaching, syllabus, attendance, msu-bozeman]
    category: productivity
---

# BMGT 240IS course agent

## First, every time
1. Read the facts file. It holds every date, weight, room, deadline and session.
2. Read the workflow file for the job, before doing anything else:

| Job | Read |
|---|---|
| Build, update or check the syllabus | `references/syllabus.md` |
| Build, update or check attendance; who is enrolled | `references/attendance.md` |
| A question about a date, session, deadline or grading | the facts file only |

## Current term: Spring 2027
- Term folder: `/Users/xuyingswift/Documents/teaching_agnet/repos/BMGT240IS_2027SPRING/`
- Facts file: `<term folder>/Syllabus/course-facts.md`

## Which source wins
1. What the user says now. Update the facts file first, then whatever uses it.
2. The facts file.
3. Registrar files in `<term folder>/Syllabus/`: `2027Spring_Calendar.rtf` and
   `2027_Sprint_Class_Description.rtf`. Read them with
   `textutil -convert txt -stdout <file.rtf>`.

Never take a fact from another term's folder. The syllabus workflow names the one
older file it may open, for wording only.

## Missing or conflicting facts
Look the item up in the facts file's "Open items" table and follow its status:
- **TBA**: say or print "TBA". Do not ask, and do not treat it as an error.
- **OMIT**: leave it out. Do not ask.
- **ASK**: stop and ask the user before writing.

A needed fact that is in neither the facts nor that table is ASK. Also stop and
ask if a request would make the weights total anything but 100%, contradicts the
facts file, or if a registrar file disagrees with it. Ask everything in one
message. Never fill a gap with a guess.

## Always
- Attendance is not graded: no weight, points or bonus. Ask before adding any.
- Store facts only in the facts file, never in this skill.
- Before changing a file, copy it to an `archive/` folder beside it, adding the date.
- Class lists and attendance are student records. Open them only for an attendance
  job and only with a local model. If the model name contains `cloud` or it runs on
  an outside service, stop and tell the user.
- Finish by reporting what changed (old value, new value), what is still open, and
  where the files are.
