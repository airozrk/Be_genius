# Be Genius

A complete study platform built on a "modes" system — each mode has its
own character and its own way of helping you learn.

## Modes

| Mode | Character | What it does | URL |
|---|---|---|---|
| Quizzes | **Genny** 🧠 | Turns a lesson into an interactive multiple-choice quiz | `/genny/` |
| Explain & Simplify | **Sage** 🎓 | Explains any text or tricky question (beginner-friendly, quick summary, or text mind map) | `/sage/` |
| Flashcards | **Memo** 🐿️ | Generates flashcards from a lesson and schedules reviews with a Leitner spaced-repetition system | `/memo/` |
| Files & Audio | **Scout** 🦊 | Reads PDFs, images of notes, or lecture recordings and extracts a summary | `/scout/` |
| Progress & Weak Spots | **Compass** 🧭 | Tracks quiz answers by question type/difficulty and highlights what to practice | `/compass/` |

All modes share one dark, purple-accented visual theme, one Be Genius
logo, and a mascot-mood system (`static/shared/mascot.css` / `.js`) so
new modes can drop in a new character without rebuilding the UI from
scratch.

## Running it

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000/`.

Make sure a `.env` file exists in the project root (copy `.env.example`)
with a valid `GEMINI_API_KEY`.

## Project structure

```
be_genius/
├── app.py                     # Entry point: creates the app, registers modes
├── templates/home.html        # Be Genius landing page (lists mode cards)
├── static/
│   ├── home/style.css         # Landing page styling only
│   └── shared/                # Shared across every new mode
│       ├── logo.svg           # Be Genius logo
│       ├── mode-base.css      # Shared layout/components (navbar, cards, buttons...)
│       ├── mascot.css         # Shared mascot mood animations
│       └── mascot.js          # Shared mascot mood/message logic
├── shared/                    # Shared Python helpers (not just static assets)
│   ├── stats.py                # Tracks per-type/per-difficulty answer stats (used by Genny + Compass)
│   └── handoff.py              # Passes extracted/generated text between modes (used by Scout, Sage, Memo, Genny)
└── modes/
    ├── genny_quiz/              # Genny — quizzes (its own bespoke CSS/character, not the shared theme)
    ├── faheem/                  # Sage — explain & simplify
    ├── zaker/                   # Memo — flashcards
    ├── scout/                   # Scout — files & audio
    └── compass/                 # Compass — progress & weak spots
```

Note: a couple of module folders still use their original working
names (`faheem/` → Sage, `zaker/` → Memo) since renaming the Python
package on disk isn't user-facing. The Flask blueprint name, URL
prefix, and everything shown in the UI all use the English character
names (`/sage/`, `/memo/`).

Every mode is fully isolated: its own routes, templates, and (where
needed) its own ML models or static files. This keeps modes from
stepping on each other as the platform grows.

## How the modes talk to each other

- **Scout → Sage / Memo / Genny**: after Scout extracts text from a
  file, its "Explain with Sage" / "Flashcards with Memo" / "Quiz me
  with Genny" buttons hand the extracted text off via
  `shared/handoff.py` (a one-time session value), so the target mode's
  input box is pre-filled automatically.
- **Genny → Compass**: every answered quiz question updates
  `shared/stats.py`, tracked by question type and difficulty.
- **Compass → Genny**: Compass's "Practice these with Genny" button
  passes the weakest question types as a `?focus=` query parameter;
  Genny shows a banner and asks Gemini to include more questions of
  those types.
- **Genny quiz → Sage**: a wrong answer shows an "Ask Sage to explain
  this" link that pre-fills Sage with that question.

## Known limitations (not addressed in this pass)

These were flagged during the original refactor and still apply, now
that more modes depend on the same patterns:

- The Premium code (`genny_vip_53`) is checked client-side in
  JavaScript, so it isn't a real access control — anyone can bypass it
  by calling the API directly. Validation needs to move server-side.
- All per-user data (quiz session, flashcard deck, Compass stats) is
  stored in the Flask session (a signed browser cookie, ~4KB limit).
  This works for a single browser/device but won't survive clearing
  cookies, switching devices, or scale well with more data. A real
  user-account system backed by a database is the natural next step,
  and would also let Compass track progress permanently instead of
  per-session.
- `FLASK_SECRET_KEY` still falls back to a hardcoded default if it's
  missing from `.env`. Fine for local development, but must be set
  explicitly before any real deployment.
- Scout sends files to Gemini as inline bytes (base64), capped at
  15 MB. Larger files, or very long audio, would need the Gemini File
  API instead of inline upload — not implemented here.
- The ML difficulty/type classifier (`modes/genny_quiz/ml_models.py`)
  is trained on a very small dataset (~32 examples). Expect uneven
  accuracy on real, varied AI-generated questions — it's a good
  starting point, not a finished classifier.
