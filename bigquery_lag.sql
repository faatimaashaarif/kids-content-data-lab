

-- Step 6: the same "views since last run" query as view_stats.py,
-- run in the BigQuery sandbox on data exported from stats.db.
-- Only change from SQLite: the table needs its full name,
-- `project.dataset.table`, in backticks.


SELECT
    channel_name,
    fetched_at,
    view_count,
    view_count - LAG(view_count) OVER (
        PARTITION BY handle
        ORDER BY fetched_at, id
    ) AS views_since_last_run

    FROM `kids-data-lab.kids_lab.channel_stats`

    ORDER BY channel_name, fetched_at, id;

    