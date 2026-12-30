---
name: interactive-lessons
description: "Build interactive web pages for teaching BMGT 240IS: simulators, guided labs, predict-then-reveal activities and practice pages for the class site. Use when the teacher asks for an interactive website, page, activity, applet, simulator or demo, or wants an older interactive page updated for Spring 2027."
---

# Interactive Lessons

Builds web activities for BMGT 240IS that work on a phone, a laptop and the classroom projector.

## Where things live
| What | Where |
|---|---|
| Site repo (**public** on GitHub Pages) | `repos/bmgt240is_2027spring_interactive_learning/` |
| Lesson pages | `activities/<slug>.html` in the site repo |
| Shared look, charts, statistics | `activities/kit/kit.css`, `activities/kit/kit.js` in the site repo |
| Starter page | `assets/template.html` in this skill |
| Finished example | `activities/day1-bonus.html` in the site repo |

## Read first
1. The finished example. Match it.
2. The comments in `kit.js`. Use its charts and statistics. Don't write your own.
3. Dates and sessions: `repos/BMGT240IS_2027SPRING/Syllabus/course-facts.md`, and the schedule in
   `Syllabus/BMGT-240IS-005-Swift-S27-Syllabus.html`. If they disagree, stop and ask.
4. The teacher's Fall pages on the same topic: `repos/2026Fall/BMGT-204IS/Labs/`,
   `Practice/`, `Lesson Plans/`. Reuse their wording and examples. Never edit them.

## Workflow
1. **Name the one idea.** What will students get wrong before, and right after? If you can't say
   it in one sentence, the page is too big.
2. **Pick the lever.** The one thing students change to see the idea move: a slider, a sample
   size, a draw button. If nothing is worth changing, suggest a slide or handout instead.
3. **Get the numbers.** Compute them in Python from a course file. Check them against the page.
4. **Build.** Copy the template to `activities/<slug>.html`. Aim for 3 to 5 steps.
5. **Link it** from `index.html` under Activities, with session and length.
6. **Check.** Fix every `FIX`. Judge every `LOOK`.
   ```bash
   S=.agents/skills/interactive-lessons/scripts
   P=repos/bmgt240is_2027spring_interactive_learning/activities
   python3 $S/check_page.py $P/<slug>.html
   node $S/test_page.mjs $P/<slug>.html <temp folder>
   node $S/test_kit.mjs $P/kit/kit.js      # only if kit.js changed
   ```
   If the kit changed, run `test_page.mjs` on every lesson page.
7. **Look at it.** Open the pictures: `projector-1-arrival`, `laptop-2-used`, `phone-2-used`,
   `dark-2-used`. The scripts can't see spoilers, swapped colors or a dull question.
   To show the page live, serve the site folder (`python3 -m http.server`) or open the file in
   Chrome. The Claude app's file preview skips `kit.js`, so the page looks dead there.
8. **Report.** File, how to run it in class (minutes per step, what to ask), sources, and
   anything you could not verify.

## How a page teaches
- **Predict, then see.** Students commit before the data appears (`data-predict`, `data-unlocks`).
- **No spoilers.** Headings and step names show before a step opens. Keep them neutral.
- **Business question first.** The term comes after they have seen the idea.
- **Wrong answers teach.** Each one says what that thinking missed. Never just "wrong".
- **One lever at a time.** Say what stays the same.
- **End with a sentence** to remember and something to say to a neighbor.
- Short sentences. Simple words. Many students read on a phone.

## Statistics rules
- Quartiles use p(n + 1), the same as Excel's `QUARTILE.EXC`. `K.percentile` does this.
- "Do not reject H₀", never "accept H₀".
- 95% confidence is about the method over many samples, not one interval.
- Don't say a gap is real without a test. Say it could be luck.
- For whole-class simulations use `K.rng(seed)` so every screen shows the same draws.
- Show the matching Excel formula (`class="xl"`) when the class does it in Excel.

## Look
- Keep each group at the same place in `series` in every chart, so its color never changes.
- At most 3 series. Never one chart with two y-axes. Bars start at zero.
- Colors come from the kit variables. No outside fonts, libraries or images.

## Hard rules
- **The site is public. Assume every student and any stranger can read the page source.**
  No graded questions, exam items, class code, passwords, student names or student data.
  Practice answers are fine; they are visible to anyone who looks.
- **Never open student records**: class lists, attendance, grades, submissions, exam results,
  student photos.
- **Lesson pages save and send nothing.** Collecting answers is the surveys' job
  (`survey/` and `apps-script/`). Don't change those unless asked.
- **Never invent data.** Use a course file and name it, or write "Illustrative" or "Simulated".
- Don't copy textbook or publisher text. Teach the idea in fresh words.
- **Don't commit or push.** A push to `main` can put the page live. The teacher decides.

## Needs
Python 3, Node 22+ and Google Chrome. Nothing to install.
