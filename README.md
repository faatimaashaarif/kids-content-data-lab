# Kids Content Data Lab

A small learning project. It collects public YouTube statistics for a few children's channels every day, stores them in a database, and shows how each channel changes over time. It also checks the latest videos for common metadata problems, and lets Claude answer questions from the data through a small MCP server.

Built with Python, SQLite, the YouTube Data API and the Model Context Protocol (MCP). It uses public data only and isn't affiliated with any of the channels.

## What it does (5 of 6 steps done)

| File | What it does |
| --- | --- |
| `fetch_stats.py` | Asks YouTube for each channel's views, subscribers and video count, and saves one row per channel |
| `view_stats.py` | Prints the history, with "views since last run" and "new videos" worked out in SQL using a window function (`LAG`) |
| `check_quality.py` | Checks the data for missing values, duplicates, stale data and odd changes, and prints PASS / WARN / FAIL |
| `fetch_videos.py` | Saves the latest 10 videos for each channel (title, description, tag count, made-for-kids flag). Running it again updates the same videos instead of adding copies |
| `check_videos.py` | Flags videos with no description, titles over 70 characters (YouTube cuts these off in search) and no tags |
| `kids_mcp.py` | A small MCP server with one read-only tool, `latest_stats`, so Claude can answer questions like "What are Blippi's latest stats?" from the database |
| `bigquery_lag.sql` | The same "views since last run" query, run in the BigQuery sandbox on data exported from `stats.db` |

Run `fetch_stats.py` once a day. After two or more runs, `view_stats.py` shows the change.

## How to run it (Mac)

```bash
cd kids-content-data-lab
python3 -m venv .venv                 # make a private space for this project's packages
source .venv/bin/activate             # switch into it (your prompt shows (.venv))
pip install -r requirements.txt       # install requests and mcp
export YOUTUBE_API_KEY="paste-your-key-here"   # only lasts for this terminal window

python3 fetch_stats.py                # step 1: save today's channel stats
python3 view_stats.py                 #         show the history and daily change
python3 check_quality.py              # step 2: check the data
python3 fetch_videos.py               # step 3: save the latest videos
python3 check_videos.py               #         check the videos
```

## Connect it to Claude (step 4)

In the Claude desktop app, go to Settings, then Developer, then Edit Config, and add this inside the outer `{ }` of `claude_desktop_config.json`, using your own full paths:

```json
"mcpServers": {
  "kids-content-data-lab": {
    "command": "/full/path/to/kids-content-data-lab/.venv/bin/python",
    "args": ["/full/path/to/kids-content-data-lab/kids_mcp.py"]
  }
}
```
Fully quit Claude (Cmd + Q), reopen it, and ask: "What are Blippi's latest stats?" The database is opened read-only, so Claude can read the data but never change it.

## Try it in BigQuery (step 6)

Export the table to a CSV, upload it to a dataset in the free BigQuery sandbox, then run `bigquery_lag.sql`:

```bash
sqlite3 -header -csv stats.db "SELECT * FROM channel_stats;" > channel_stats.csv
```

In BigQuery: create a dataset (`kids_lab`), create a table from the uploaded CSV with schema auto-detect (`channel_stats`), and run the query.

## Roadmap

1. **Collect the data** (done): daily channel stats into SQLite
2. **Check the data** (done): missing values, duplicates, stale data, odd changes
3. **Check the videos** (done): missing descriptions, very long titles, missing tags
4. **Let AI use it** (done): an MCP server so Claude can answer questions from the database
5. **Test the AI**: 10 questions with known answers, and a score
6. **Try BigQuery** (done): load the data into the free sandbox and rerun the `LAG` query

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
- *Read-only by default:* the MCP server opens the database with `mode=ro`, so an AI tool can look at the data but can't change or delete anything. Giving a tool the least access it needs felt like the right default.
- *Libraries change:* most MCP tutorials use version 1 of the Python library (`FastMCP`), but version 2 renamed it to `MCPServer`. I checked the current version rather than copying old examples.
- *Same SQL, bigger warehouse:* my LAG query ran in BigQuery with only one change, the full table name in backticks (`project.dataset.table`). BigQuery also tells you how much data a query will scan before it runs, because that's how it charges, so selecting only the columns you need matters at scale.

## How I built this

I built this project step by step with Claude as a mentor. Claude explained some parts, answered my questions and helped me debug. Where I could, I wrote majority parts myself so I'd properly understand what I was writing rather than just trusting the output.

Parts I wrote myself:
- The "new videos" column in `view_stats.py` (`video_count` and `videos_since_last_run`)
- The long-title and no-tags checks in `check_videos.py`, including fixing my own bugs (a missing comma before the query values, and `= NULL`, which never matches in SQL, so I changed it to `IS NULL`)
- `kids_mcp.py`: I typed the whole server myself with Claude explaining a few parts, and worked out its SQL query (table, filter and newest-first ordering). I then tested it, set up the Claude connection and checked it answered with real data.
- `bigquery_lag.sql`: I set up the BigQuery dataset and table myself, then typed and adapted my LAG query for BigQuery, working out the full table name with backticks.


