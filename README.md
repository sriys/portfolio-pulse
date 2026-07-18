# Portfolio Pulse

A Claude-powered daily digest for a personal stock watchlist — turns raw price data into a short, plain-English briefing per stock, without ever telling you to buy or sell.

By Sriya Nallaparaju.

## Why I built this

I follow a handful of stocks out of genuine interest in markets and finance, but checking price action across multiple apps every morning is tedious, and raw numbers don't tell you *why* something moved. This pulls a lightweight price snapshot for each ticker on my watchlist and has Claude turn it into a short, readable note — the kind of thing I'd actually want to read over breakfast.

It's intentionally not a trading bot and gives no buy/sell signals. The point is information literacy, not automation of decisions I should be making myself.

## What it does

1. Reads a CSV watchlist (ticker, company, and *why* I'm watching it — that context shapes what Claude focuses on).
2. Pulls a same-day price snapshot for each ticker (no API key required, via Stooq).
3. Asks Claude to write a short, honest paragraph per stock — what happened, why it might matter, explicitly flagging when data is too thin to say much.
4. Outputs a clean Markdown digest.

## Tech stack

- **Claude API** (`anthropic` SDK) for the actual writing
- `requests` for the price snapshot
- Plain CSV/Markdown — no database needed for something this lightweight

## Running it

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"

python digest.py --watchlist watchlist.csv --mode digest --out digest.md
```

`watchlist.csv` in this repo has a few sample tickers — swap in your own.
