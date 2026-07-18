"""
Portfolio Pulse
================
A Claude-powered daily digest for a personal stock watchlist.

Instead of scrolling five different finance apps every morning, this reads
a watchlist (ticker + why you're watching it), pulls each stock's recent
price action, and asks Claude to write one tight, plain-English paragraph
per stock: what moved, why it might matter, and what to watch next. No
"buy/sell" calls — this is a briefing tool, not investment advice.

Usage:
  python digest.py --watchlist watchlist.csv --mode digest   # full write-up
  python digest.py --watchlist watchlist.csv --mode brief    # 1-line per stock
  python digest.py --watchlist watchlist.csv --out digest.md
"""

import os
import csv
import json
import argparse
from datetime import datetime
from pathlib import Path

import requests
from anthropic import Anthropic

CONFIG = {
    "anthropic_api_key": os.getenv("ANTHROPIC_API_KEY", ""),
    "your_name": os.getenv("YOUR_NAME", "Your Name"),
}

DISCLAIMER = (
    "This digest summarizes public price/news data for personal tracking "
    "only. It is not investment advice."
)


def read_watchlist(path: str) -> list[dict]:
    """CSV columns: ticker, company, why_watching"""
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def get_price_snapshot(ticker: str) -> dict:
    """Pull a lightweight, no-key-required price snapshot from Stooq.
    Falls back to a placeholder if the request fails (e.g. no network)."""
    try:
        url = f"https://stooq.com/q/l/?s={ticker.lower()}&f=sd2t2ohlcv&h&e=csv"
        resp = requests.get(url, timeout=6)
        reader = csv.DictReader(resp.text.splitlines())
        row = next(reader)
        return {
            "ticker": ticker,
            "close": row.get("Close"),
            "open": row.get("Open"),
            "high": row.get("High"),
            "low": row.get("Low"),
            "volume": row.get("Volume"),
            "date": row.get("Date"),
        }
    except Exception:
        return {"ticker": ticker, "close": "n/a", "note": "price fetch failed"}


def build_prompt(watchlist_row: dict, snapshot: dict, mode: str) -> str:
    length = "one tight paragraph (3-4 sentences)" if mode == "digest" else "a single sentence"
    return f"""You are writing a personal watchlist briefing, not financial advice.
Write {length} on {watchlist_row['company']} ({watchlist_row['ticker']}).

Context for why this stock is being watched: {watchlist_row.get('why_watching', 'general interest')}
Latest snapshot: {json.dumps(snapshot)}

Rules:
- Plain English, no jargon without explaining it.
- No "buy" or "sell" recommendations — describe what happened and why it might matter.
- If snapshot data is thin, say so honestly rather than inventing numbers.
- Do not use the word "delve"."""


def run_digest(watchlist_path: str, mode: str, out_path: str | None):
    if not CONFIG["anthropic_api_key"]:
        raise SystemExit("Set ANTHROPIC_API_KEY before running.")

    client = Anthropic(api_key=CONFIG["anthropic_api_key"])
    watchlist = read_watchlist(watchlist_path)

    lines = [f"# Portfolio Pulse — {datetime.now().strftime('%B %d, %Y')}", ""]
    lines.append(f"_{DISCLAIMER}_\n")

    for row in watchlist:
        snapshot = get_price_snapshot(row["ticker"])
        prompt = build_prompt(row, snapshot, mode)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        text = response.content[0].text.strip()
        lines.append(f"## {row['company']} ({row['ticker']})")
        lines.append(text)
        lines.append("")

    output = "\n".join(lines)
    print(output)
    if out_path:
        Path(out_path).write_text(output, encoding="utf-8")
        print(f"\nSaved to {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Portfolio Pulse — Claude-powered watchlist digest")
    parser.add_argument("--watchlist", default="watchlist.csv")
    parser.add_argument("--mode", choices=["digest", "brief"], default="digest")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    run_digest(args.watchlist, args.mode, args.out)


if __name__ == "__main__":
    main()
