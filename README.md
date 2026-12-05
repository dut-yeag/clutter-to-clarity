# Clutter to Clarity

Turn a messy class schedule table into a clean weekly view.

School portals give schedules as dense tables that are hard to read at a glance. Clutter to Clarity takes that raw table, splits each course into its days, times and rooms, converts times to 12-hour format, and shows everything grouped by day in Monday-to-Sunday order. The original data is kept as is; only the layout changes. The weekly view can be saved as an image.

Built by team 3CS.

## How it works

1. **Paste**: copy the raw schedule table from the school portal (one course per line, columns separated by tabs).
2. **Parse**: each line is split into course code, title, section, units, days, times and rooms. Courses that meet on several days (for example `F / T`) become one entry per day.
3. **Structure**: times become 12-hour (`13:00-14:50` → `1:00 PM - 2:50 PM`), entries are grouped by day and sorted by start time.
4. **Display**: day cards with room badges (online classes are marked), times, course codes and sections. **Download Image** saves the view as a PNG.

### Input format

```
CODE<TAB>TITLE<TAB>SECTION<TAB>UNITS<TAB>DAYS<TAB>TIMES<TAB>ROOMS
CS101	INTRO TO PROGRAMMING	A1	3	M / W	08:00-09:30 / 08:00-09:30	ONLINE / R204
```

Day codes: `M`, `T`, `W`, `TH`, `F`, `S`, `SU`.

## Two versions

| Folder | What it is | Needs a server? |
|---|---|---|
| `app.py` + `schedule_logic.py` | The original Flask app, with the parser in Python and a `/api/v1/reformat` endpoint | Yes (Python) |
| `web/index.html` | The same app with the parser rewritten in JavaScript, so it runs entirely in the browser | No |

### Run the Flask app

```
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000

### API

`POST /api/v1/reformat` with JSON `{ "scheduleText": "..." }` returns the schedule grouped by day:

```json
{
  "Monday": [
    { "courseCode": "CS101", "title": "INTRO TO PROGRAMMING", "section": "A1",
      "day": "Monday", "timeRange": "8:00 AM - 9:30 AM", "rawStartTime": "08:00", "room": "ONLINE" }
  ]
}
```

### Run the web version

Open `web/index.html` in a browser. Nothing to install.

## Deploy the web version for free (Vercel)

1. Push this repository to GitHub.
2. On vercel.com: **Add New → Project**, then import the repository.
3. Set **Root Directory** to `web`, leave the framework as **Other** and the build command empty.
4. Deploy. You get a public link you can share and add to a portfolio.

## Tech

Python, Flask, JavaScript, Tailwind CSS, Lucide icons, html2canvas.
