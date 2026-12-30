---
name: msu-slides
description: "Build or restyle PowerPoint decks for BMGT 240IS in Montana State University (MSU) branding. Use for any lecture slides, session deck, review deck or pptx in this workspace, and to check a deck against MSU brand rules."
---

# MSU Slides

Makes MSU-branded PowerPoint decks for BMGT 240IS on the official MSU template.

## Read first
1. `references/brand.md`: the brand rules.
2. `references/spec.md`: the slide types.
3. Facts file: `repos/BMGT240IS_2027SPRING/Syllabus/course-facts.md`. Dates, sessions, grading.
4. Session topics: the schedule in
   `repos/BMGT240IS_2027SPRING/Syllabus/BMGT-240IS-005-Swift-S27-Syllabus.html`.

If the facts file and the syllabus disagree, stop and ask. Never guess a date or a topic.

## Setup (once)
```bash
cd .agents/skills/msu-slides
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

## Workflow
1. **Scope.** Which session, chapter sections and length? A 75-minute class holds about 20 to
   30 slides, less any quiz or lab time. Ask only for what you can't find.
2. **Gather.** Read the sources below for that topic.
3. **Outline.** One idea per slide. Send a one-line-per-slide outline first if the deck is
   over 15 slides and the user is there to answer.
4. **Write the spec** as JSON in the scratchpad or a temp folder, not in the course repo.
5. **Build.**
   ```bash
   S=.agents/skills/msu-slides
   $S/.venv/bin/python $S/scripts/build_deck.py spec.json "<output>.pptx"
   ```
6. **Check the brand.** Fix every `FIX` line. Judge each `LOOK` line.
   ```bash
   $S/.venv/bin/python $S/scripts/check_deck.py "<output>.pptx"
   ```
7. **Look at it.** Render to a temp folder, open `sheet.png`, then any slide that looks tight.
   Fix overflow, overlap and crowding in the spec, then rebuild.
   ```bash
   $S/.venv/bin/python $S/scripts/render_deck.py "<output>.pptx" <temp folder>
   ```
   Quick Look is a rough preview: it hides chart axis titles, number formats and slide numbers.
   Ask the user to flip through charts and footers once in PowerPoint before class.
8. **Report.** File link, slide count, sources used, and anything unverified.

## Where decks go
- `repos/BMGT240IS_2027SPRING/Sessions/<week folder>/Session_NN_YYYY-MM-DD_Topic.pptx`
- The builder copies an existing file to `archive/` before replacing it.
- Hand edits made in PowerPoint are lost on a rebuild. If the user edited the deck, ask first.

## Sources
| Need | Where |
|---|---|
| Teaching notes by chapter | `repos/BMGT240IS_2027SPRING/Chapters/CAMM_EMBS_9e_IM/` |
| Publisher slides, for coverage only | `repos/BMGT240IS_2027SPRING/Chapters/CAMM_EMBS_9e_PPTs/` |
| Data | `repos/BMGT240IS_2027SPRING/DATAFiles/`, `Datasets/` |
| Last term's lessons and voice | `repos/2026Fall/BMGT-204IS/Lesson Plans/`, `Practice/` |

- Fall 2026 is for ideas and wording. Never take its dates, weights or session numbers.
- The PDF in `Book/` is the 7th edition. The course uses the 9th. Check section numbers.

## Teaching style
- Titles state the point: "Two outliers pull the mean up", not "Mean".
- Open with a business question. Work one example fully. Then have students try one.
- Include a `question` slide about every 10 minutes.
- Put the talk in `notes`, not on the slide.
- Ask what the number means, not only how to get it.

## Hard rules
- **Never open student records**: class lists, attendance, grades, submissions, exam results,
  student photos. In 2026Fall that means `Attendance`, `grading`, `Assignment Submissions`,
  `Exam 1 students results`, `Photos` and class lists in `Syllabus`.
- **Never invent data.** Compute every number from a course file, or label it "illustrative".
- **Don't copy publisher slides or textbook passages.** Teach the idea in fresh words and cite
  the section.
- Never edit files in `2026Fall`.
- No quiz passwords or answer keys on slides or in notes.
