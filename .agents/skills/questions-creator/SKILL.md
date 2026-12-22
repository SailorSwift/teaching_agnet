---
name: questions-creator
description: "Read an example question, create similar ones from a dataset or info."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [teaching, questions, exams, datasets, statistics, business-analytics]
---

# Questions Creator

Creates new exam/practice questions that mirror a given example, grounded in a real
dataset or topic the teacher provides. For BMGT 240IS (Business Analytics, MSU), but
usable for any course.

## When to use

- Teacher gives one example question + a dataset or topic and asks for similar questions.
- Teacher wants a question bank for a chapter, lab, or exam.
- Teacher wants variations of a question at different difficulty levels.

## Inputs (ask only for what's missing)

1. **Example question** — the template to mirror. Required.
2. **Dataset or topic info** — a file path (xlsx/csv in the course repo), a pasted
   table, or a description of the concept. Required.
3. **Count** — how many questions. Default: 5.
4. **Difficulty** — easy/medium/hard or a mix. Default: mix.
5. **Format** — multiple choice, numeric answer, open response, Excel task. Default:
   match the example's format.

## Workflow

### 1. Read the example

Extract the question's DNA before writing anything:

- **Concept** — what is being tested (mean, CI, pivot table, regression, chart reading…)
- **Skill level** — recall, apply, interpret, evaluate
- **Format** — MC, numeric, open-ended, spreadsheet task
- **Data dependency** — does it need specific values from a dataset, or is it self-contained?
- **Distractor pattern** (MC only) — what makes wrong answers plausible (sign errors,
  off-by-one, misread columns, common misconceptions)

### 2. Profile the data

If given a dataset file, inspect it first — never write questions from assumptions
about the data:

```bash
python3 -c "
import openpyxl, sys
wb = openpyxl.load_workbook(sys.argv[1], read_only=True)
for ws in wb.worksheets:
    print('SHEET:', ws.title, ws.max_row, 'rows x', ws.max_column, 'cols')
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i > 5: break
        print(' ', row)
" <path-to-file>
```

Note: column names, units, row count, value ranges, anything odd (missing values,
outliers). If openpyxl is unavailable, use the hermes documents venv:
`$(hermes pm environment documents --extra documents)`.

For a CSV, `head` it. For a pasted table, use it as given.

### 3. Generate

For each question:

- Mirror the example's structure exactly (same concept family, same format, same
  cognitive level) unless the teacher asked for variation.
- **Use real values from the dataset.** Compute the actual answer from the data —
  never estimate. For numeric answers, run the computation in Python and record it.
- Vary the surface: different columns, different subsets of rows, different angles on
  the same concept. Never paraphrase the example with new nouns — that's a fake
  variation.
- For MC questions, build distractors from real errors a student would make
  (computed wrong on purpose: wrong column, wrong formula, sign flip, rounding).
- Label difficulty: easy (direct lookup/formula), medium (multi-step), hard (interpret
  or synthesize).

### 4. Answer key

Every question ships with:

- The correct answer, **computed from the data** (show the computation for numeric ones)
- Which columns/rows it uses
- What it tests (concept + skill level)
- For MC: why each distractor is wrong

### 5. Deliver

Default output: a markdown file at
`repos/BMGT240IS_2027SPRING/QuestionBank/<topic>_<date>.md` with questions first,
answer key in a clearly separated section at the bottom (so the teacher can split
student handout from key).

If the teacher wants a different location or format (docx, per-chapter file), follow
their instruction.

## Rules

- Never fabricate dataset values. If a question needs a number, compute it from the
  file or state that the data is missing.
- Never use real student names or records.
- Keep question wording at the course level: short, concrete, business-framed.
- If the example question is ambiguous about what it tests, ask before generating —
  one clarifying question beats ten wrong questions.
- If the dataset doesn't support the example's concept (e.g., example is about time
  series but data is cross-sectional), say so and offer the closest variant.

## Output template

```markdown
# <Topic> — Questions (<count>, <difficulty>)

Source: <dataset path or topic description>
Based on example: <one-line summary of the example question>

## Questions

1. <question text>
   <options if MC>

## Answer Key  (teacher copy — remove before distributing)

1. **Answer:** <answer>
   **Work:** <computation>
   **Uses:** <columns/rows>
   **Tests:** <concept, skill level>
```