# CIE II Study OS · Semester 5

An offline, single-file study app for seven Semester 5 subjects (Units 3–5), plus one-click per-subject PDFs.

Open **`index.html`** (or `Semester5_CIE2_Study_Guide.html`) in any modern browser.

## What's inside
- **Home** lists seven subjects in a grid or compact list. Select a subject to study, download a PDF, or resume your last tab.
- **Topic search** works offline. Press Ctrl+K or Cmd+K to search by topic, subject or course code. Use the arrow keys and Enter to open a result.
- **Subject workspace**: tabs for Battle Plan & Hit List · Unit 3 · Unit 4 · Unit 5 · 1-Page Cheat Sheet · Flashcards · Timed Mocks.
- **90-min Panic Mode**: shows only ★★★ topics, their simulators and master answers.
- **Appearance** starts with a lavender graph-paper theme. The dark theme brings back the glowing crystal. Drag to turn the cube or scroll to open it up. Pause stops the animation and skips the scroll sequence. Reduced motion starts paused.
- **Focus timer** runs a 25-minute session. The time remaining appears in the toolbar as you study. Click it to pause or resume. The session survives a page reload and runs independently of mock exams.
- **3-act topics** (currently **CI51 Big Data**): Question Radar (archetypes + real paper wordings) → Zero-to-Hero (vibe, step-through animated SVG simulator, breakdown, examiner trap) → Master Answer (mark-tagged, sketch, code/table, twist adaptor, *Practice blind* toggle, *I can write this cold*).
- **Flashcards**: 3D flip, Space / ← → / F / L shortcuts, *Still fuzzy* re-queues, *Locked in* persists.
- **Timed mocks**: 60-min timer, auto-graded MCQs, rubric checklists that score your best two questions out of 30 live.
- Progress is stored in your browser (localStorage).

## Rebuild (Windows)
1. Install Python 3.10+ and Node.js.
2. Double-click **`setup.bat`** once. It creates `.venv` and downloads Chromium into `.playwright-browsers` (both inside this folder), then builds.
3. After editing content, double-click **`build.bat`** (`build.bat --no-pdf` skips PDFs).

Other OS: `pip install -r source/requirements.txt && python -m playwright install chromium && python source/build.py`

## Outputs
| Path | What |
|---|---|
| `index.html`, `Semester5_CIE2_Study_Guide.html` | Interactive app (fonts, KaTeX and code bundled) |
| `build/print/<CODE>_print.html` | Print-engineered A4 edition per subject |
| `pdfs/<CODE>_..._CIE2_Guide.pdf` | Vector PDFs with clickable bookmarks, running header and page numbers |
| `pdfs/manifest.js` | Tells the app which PDFs exist; if the folder is missing, *Download PDF* falls back to printing only that subject |

## Editing content
- `source/<CODE>.study` — explanation layer (intuition, key ideas, examples, code) for every topic.
- `source/<CODE>.acts` — 3-act layer: stars, archetypes, PYQs, simulator, trap, master answers, twists, flashcards, hit-list bonus, PYQ bank. Only `CI51.acts` exists so far; add one per subject to upgrade it.
- `source/sims.py` — simulator definitions (nodes, edges, steps). Python renders the static SVG, `guide.js` animates it.
- `source/layout.html`, `source/guide.css` + `guide.css.more` + `app.css`, `source/guide.js` — shell, styles, behaviour.
- `source/screen.css`, `source/subject_art.py` `source/crystal.js` and `source/motion.js` supply the interactive styling, course emblems, home animation and timer.
- `source/build.py` → `studyos.py` → `build_parts.py` / `build_practice.py` — the build.
