# JKK Radar

Live dashboard at [jkk-radar.vercel.app](https://jkk-radar.vercel.app)

Finding a good public housing apartment in central Tokyo is mostly about timing. JKK Tokyo (Tokyo Metropolitan Housing Supply Corporation) listings appear and disappear quickly, so I built JKK Radar to watch vacancies automatically and ping Telegram when solid matches open up near my target area.

## What it does

- Scans JKK (and UR) Tokyo listings on a 15-minute GitHub Actions schedule.
- Filters apartments by distance from a target location (default: Shinjuku) and monthly rent.
- Enriches matches with transit travel times via the Google Maps Directions API and caches geocoded coordinates in `geocache.json`.
- Deduplicates listings with `seen_apartments.json` and sends capped daily Telegram alerts (top matches per day so it never spams).
- Publishes `results.json` to a lightweight static web dashboard on Vercel.

## Running locally

```bash
git clone https://github.com/garahan/jkk-radar.git
cd jkk-radar
pip install -r scraper/requirements.txt
cp .env.example .env
```

Fill in `.env`:

```env
TELEGRAM_BOT_TOKEN="your-bot-token"
TELEGRAM_CHAT_ID="your-chat-id"
GOOGLE_MAPS_API_KEY="optional-for-transit-times"
```

Run a scan:

```bash
export $(cat .env | xargs)
python scraper/scraper.py
```

## Automated monitoring

Set `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, and (optionally) `GOOGLE_MAPS_API_KEY` in **Settings -> Secrets and variables -> Actions**. The workflow in `.github/workflows/` runs automatically and commits refreshed results.
