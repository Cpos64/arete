# Arete

*Aretē* (ἀρετή) — excellence of character, virtue in action.

A twice-daily practice journal: a quick **Morning Focus** entry to set your
virtue for the day, a quick **Evening Reflection** to rate yourself and note
what you learned. The two are paired into one daily **journal entry** you can
read back later. A separate **Goals** tab tracks longer-running goals with
deadlines.

## Daily flow

**Morning — Focus**
- Which virtues will you focus on today? (up to 3, from your own catalog)
- A thought to meditate on
- One thing to improve today

**Evening — Reflection**
- Rate yourself 1-5 on each virtue you focused on
- How was today, overall? (Good / Mixed / Bad)
- Any errors or missteps?
- What did you learn?
- Sum up today in one sentence

Once both are done, the day is combined into a single readable journal entry
(Timeline → pick a date). Evening softly gates until the configured time
(default 6:00 PM) but can always be started early.

## Virtues

Your virtue catalog lives on its own tab (`/virtues`) — start from the
built-in list (Temperance, Discipline, Patience, Honesty, Courage, Humility,
Diligence, Gratitude, Justice, Wisdom) and add or remove your own anytime.

## Goals

The Goals tab tracks longer-running goals, separate from the daily practice.
Each goal gets an optional deadline date and a timeframe label (This Week /
This Month / This Quarter / Someday), and a status you tap through
(Not started → In progress → Done). Overdue goals are flagged.

## Run it

```
arete.bat
```

or manually:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000

## Data

Entries are stored locally in `data/arete.db` (SQLite), not committed to git.
Gating times can be overridden in `data/config.json`:

```json
{ "morning_time": "06:00", "evening_time": "18:00" }
```

## Stack

FastAPI + Jinja2 templates + vanilla JS/CSS. No build step, no account, no
network calls — everything lives on this machine.
