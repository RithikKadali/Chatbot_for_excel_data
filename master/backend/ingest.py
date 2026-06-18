"""One-shot script: load meetings.xlsx into SQLite for the SQL agent."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent
DEFAULT_XLSX = ROOT.parent.parent / "meetings.xlsx"   # langchain_RAG_EXCEL/meetings.xlsx
STORE_DIR = ROOT / "store"
DB_PATH = STORE_DIR / "meetings.db"

COLUMN_MAP = {
    "Meeting ID": "meeting_id",
    "Meeting Date": "meeting_date",
    "Start Time": "start_time",
    "End Time": "end_time",
    "Duration (min)": "duration_min",
    "Title": "title",
    "Description": "description",
    "Attendees": "attendees",
    "Organizer": "organizer",
    "Location": "location",
    "Status": "status",
}


def ingest(xlsx_path: Path = DEFAULT_XLSX) -> int:
    if not xlsx_path.exists():
        raise FileNotFoundError(f"Excel file not found: {xlsx_path}")

    STORE_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_excel(xlsx_path, sheet_name="Meetings")
    df = df.rename(columns=COLUMN_MAP)

    # Stringify time/date so SQLite stores them predictably.
    if "meeting_date" in df:
        df["meeting_date"] = pd.to_datetime(df["meeting_date"]).dt.strftime("%Y-%m-%d")
    for col in ("start_time", "end_time"):
        if col in df:
            df[col] = df[col].astype(str)

    engine = create_engine(f"sqlite:///{DB_PATH}")
    df.to_sql("meetings", engine, if_exists="replace", index=False)

    print(f"Ingested {len(df)} rows -> {DB_PATH}")
    return len(df)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_XLSX
    ingest(path)
