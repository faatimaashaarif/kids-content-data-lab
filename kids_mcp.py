"""
WHAT:  A small MCP server that gives Claude one read-only tool.
IN:    stats.db (made by fetch_stats.py)
OUT:   one tool Claude can call: latest_stats(handle)
"""

import sqlite3
from pathlib import Path

from mcp.server.mcpserver import MCPServer


# settings

DB_FILE = Path(__file__).parent / "stats.db"  # full path to stats,db

# creates your server and gives it a name, which is the name Claude will see.
server = MCPServer("kids-content-data-lab")

# the tool


@server.tool()
def latest_stats(handle: str) -> dict:
    """Get the most recent saved stats for one channel, e.g. @Blippi."""
    conn = sqlite3.connect(f"file:{DB_FILE}?mode=ro", uri=True)
    row = conn.execute(
        """
        SELECT channel_name, view_count, subscriber_count, video_count, fetched_at
        FROM channel_stats
        WHERE handle = ?
        ORDER BY fetched_at DESC, id DESC
        LIMIT 1
        """,
        (handle,),
    ).fetchone()
    conn.close()
    if row is None:
        return {"error": f"No data for {handle}. Try @CoComelon, @Blippi, @LittleAngel or @Morphle."}

    name, views, subs, videos, fetched_at = row
    return {
        "channel": name,
        "views": views,
        "subscribers": subs,
        "videos": videos,
        "fetched_at": fetched_at,
    }


if __name__ == "__main__":
    server.run()
 