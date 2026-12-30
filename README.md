# teaching_agnet

AI-powered workspace for teaching **BMGT 240IS (Business Analytics)** at Michigan State University.

One outer repo pulls in all course-related repos under `repos/`, so an AI agent gets the full picture — syllabus, sessions, datasets, quizzes, surveys — while each underlying repo keeps its own git history and ships independently.

> **Based on [raffertyuy/repo-of-repos](https://github.com/raffertyuy/repo-of-repos)** (template v0.6.1). Run `/sync-template` to pick up upstream improvements.

## What's in the workshop

| Entry | What it is |
|---|---|
| `repos/BMGT240IS_2027SPRING/` | Course materials for Spring 2027 — syllabus, 16 weekly session folders, chapter materials, DATAFiles, datasets, quizzes, assignments, projects, test bank |
| `repos/bmgt240is_2027spring_interactive_learning/` | Anonymous class surveys on GitHub Pages + Google Apps Script (Day 1, weekly check-in, mid-semester, end-of-semester) |
| `bmgt240is_course_banner.png` / `bmgt240is_course_banner_16x9.png` | Canvas course banner artwork (16:9 and 4:1 variants) |
| `_plans/` | Implementation plans (plan → implement workflow) |
| `docs/` | Workspace reference docs |

## Getting started

1. **Add repos** — declare them in `repos/repos.yaml`, then run `/pull-all-repos` to clone/pull everything. Or add one at a time with `/add-repository <url>`.
2. **Customize** — project context lives in `AGENTS.md` (read by Claude Code, Copilot, and Codex); skills live in `.agents/skills/`.
3. **Start working** — use the plan-implement workflow below, or just ask the agent.

## Workspace skills

| Skill | What it does |
|---|---|
| `bmgt-240is` | Course agent — syllabus, attendance, dates, grading. Reads `Syllabus/course-facts.md` as the single source of truth |
| `questions-creator` | Builds new exam/practice questions modeled on an example, grounded in a real dataset |
| `msu-slides` | Builds PowerPoint decks on the official Montana State template and checks decks against MSU brand rules |
| `interactive-lessons` | Builds interactive teaching pages for the class site and tests them on phone, laptop and projector sizes |
| `/pull-all-repos` | Clone/pull all repos, regenerate `repos/repos.md` |
| `/create-plan` + `/implement-plan` | Plan-first workflow: plan with steps and pseudocode, then execute and check off |
| `/commit-all-repos` | Commit and push each sub-repo, then the root workspace |

## Project structure

```
.
├── AGENTS.md                    # Canonical instructions for all AI agents
├── CLAUDE.md                    # Pointer → @AGENTS.md
├── TEMPLATE_VERSION             # Upstream template version
├── repos/
│   ├── repos.yaml               # Workspace manifest
│   ├── BMGT240IS_2027SPRING/    # Course repo (git)
│   └── bmgt240is_2027spring_interactive_learning/  # Surveys repo (git)
├── _plans/                      # Implementation plans
├── docs/                        # adding-repos, workspace-manifest, cross-tool-sync
└── .agents/skills/              # Canonical skills (Claude Code / Copilot / Codex)
```

## Course repo layout

`repos/BMGT240IS_2027SPRING/` — the heart of the workspace:

- **`Syllabus/`** — course facts, policies (dates, weights, room)
- **`Sessions/`** — 16 weekly folders (`Week1_Jan12_Jan14` … `Week16_final_Week`), each with slides, readings, and per-week question banks
- **`DATAFiles/`** + **`Datasets/`** — textbook data files (Ch01–Ch15) and practice datasets
- **`Quizzes/`**, **`Assignments/`**, **`Projects/`**, **`Test_Bank/`** — graded materials
- **`Chapters/`**, **`Book/`** — chapter-level teaching materials
- **`Excel_Practices/`** — Excel exercise files

## Conventions

- **Writes are single-repo.** One session modifies one repo at a time; reads are cross-repo.
- **Canvas imports**: quizzes import as QTI 2.1 zips — whole-number points per item; true/false items typed as `true_false_question`; matching questions sum to exactly 100.
- **Course banners** are designed at the Canvas display ratio (~16:9, renders at 262×146 px) and delivered at 2–4× resolution for retina.
- **Surveys** are anonymous; the class code lives only in the Google Apps Script editor, never in the public GitHub copy.

## Template notes

This workspace started as the repo-of-repos template. The pattern: an outer agent repo sees one workspace; commits still flow back to each underlying repo's own origin. For the longer write-up, see the [accompanying blog post](https://raffertyuy.com/raztype/repo-of-repos-pattern/).

## License

MIT