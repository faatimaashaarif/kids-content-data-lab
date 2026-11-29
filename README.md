# Kids Content Data Lab

A small learning project. It collects public YouTube statistics for a few children's channels every day, stores them in a database, and shows how each channel changes over time. It also checks the latest videos for common metadata problems.

Built with Python, SQLite and the YouTube Data API. It uses public data only and isn't affiliated with any of the channels.

## What it does (steps 1 to 3 of 6)

| File | What it does |
| --- | --- |
| `fetch_stats.py` | Asks YouTube for each channel's views, subscribers and video count, and saves one row per channel |
| `view_stats.py` | Prints the history, with "views since last run" and "new videos" worked out in SQL using a window function (`LAG`) |
| `check_quality.py` | Checks the data for missing values, duplicates, stale data and odd changes, and prints PASS / WARN / FAIL |
| `fetch_videos.py` | Saves the latest 10 videos for each channel (title, description, tag count, made-for-kids flag). Running it again updates the same videos instead of adding copies |
| `check_videos.py` | Flags videos with no description, titles over 70 characters (YouTube cuts these off in search) and no tags |

Run `fetch_stats.py` once a day. After two or more runs, `view_stats.py` shows the change.

## How to run it (Mac)

```bash
cd kids-content-data-lab
python3 -m venv .venv                 # make a private space for this project's packages
source .venv/bin/activate             # switch into it (your prompt shows (.venv))
pip install -r requirements.txt       # install requests
export YOUTUBE_API_KEY="paste-your-key-here"   # only lasts for this terminal window

python3 fetch_stats.py                # step 1: save today's channel stats
python3 view_stats.py                 #         show the history and daily change
python3 check_quality.py              # step 2: check the data
python3 fetch_videos.py               # step 3: save the latest videos
python3 check_videos.py               #         check the videos
```

## Roadmap

1. **Collect the data** (done): daily channel stats into SQLite
2. **Check the data** (done): missing values, duplicates, stale data, odd changes
3. **Check the videos** (done): missing descriptions, very long titles, missing tags
4. **Let AI use it**: an MCP server so Claude can answer questions from the database
5. **Test the AI**: 10 questions with known answers, and a score
6. **Try BigQuery**: load the data into the free sandbox and rerun the `LAG` query

## What I learned

- *Testing found a bug:* two runs in the same second got the same timestamp, so the "since last run" order was a coin toss. Fixed by ordering by `fetched_at, id`.
- *Key rotation:* I exposed my API key while setting up, so I rotated it in Google Cloud and deleted the old one. Keys now live only in an environment variable.
- *Source refresh rate:* two runs a few minutes apart gave identical view counts. YouTube refreshes public counts periodically, so daily runs are enough.
- *Quality checks caught a real issue on day 2:* CoComelon and Little Angel showed exactly the same view counts as the day before. That's not believable, so it's YouTube not refreshing its public counts yet. I made it a WARN rather than a FAIL, because the pipeline isn't broken but the number shouldn't be trusted on its own.
- *Wrote my first change:* added a "new videos" column to view_stats.py. It showed Little Angel uploaded a video while its views stayed at 0, which proves the view count was stale on YouTube's side.
- *Stale counts catch up:* Little Angel's views were frozen for 3 days while it kept uploading, then jumped by 10.4 million at once. The data was late, not wrong, which is why "odd changes" is a WARN, not a FAIL.
- *Wrote my own checks:* in check_videos.py I wrote the long-title and no-tags checks. Along the way I fixed a silent bug: `= NULL` never matches anything in SQL, so empty values need `IS NULL`.
- *What the videos showed:* every channel uploads about one video a day. Over half of the latest titles (22 to 25 of 40) are longer than 70 characters, which is probably deliberate for search, so it's a question for a content team rather than a mistake. Tag counts ranged from 16 to 52.
- *Replace vs keep history:* channel stats use a plain `INSERT` because I want a history to compare days. Videos use `INSERT OR REPLACE` because I only need each video's current details.
