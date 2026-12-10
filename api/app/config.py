import os
from datetime import date


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://gold:gold@localhost:5432/gold")
JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-secret-change-me-before-deploying")
SESSION_DAYS = int(os.getenv("SESSION_DAYS", "30"))
# Cookies must be Secure in production (HTTPS); local dev runs on plain http.
COOKIE_SECURE = _bool("COOKIE_SECURE", False)
# Price source for scheduled updates: "dukascopy" (real) or "sample" (offline demo data).
PRICE_SOURCE = os.getenv("PRICE_SOURCE", "dukascopy")
# Run the price updater inside the API process (one Railway service, no separate cron).
ENABLE_SCHEDULER = _bool("ENABLE_SCHEDULER", False)
UPDATE_INTERVAL_MIN = int(os.getenv("UPDATE_INTERVAL_MIN", "15"))
# How many markets the updater refreshes at once (each is a handful of small downloads).
UPDATE_WORKERS = max(1, int(os.getenv("UPDATE_WORKERS", "3")))
# Downloads from the price feed: at most this many at once, and this many seconds apart. The free feed
# throttles clients that ask faster (see app.ingest._get).
FEED_CONCURRENCY = int(os.getenv("FEED_CONCURRENCY", "2"))
FEED_MIN_GAP = float(os.getenv("FEED_MIN_GAP", "0.25"))
# Backup price source when the main feed refuses a download or lacks a market: "yahoo" or "" for none.
BACKUP_SOURCE = os.getenv("BACKUP_SOURCE", "yahoo").strip().lower()
# A market outside the core list stays up to date for this many days after someone last opened it.
ACTIVE_DAYS = int(os.getenv("ACTIVE_DAYS", "14"))
SYMBOL = "XAUUSD"
# Oldest hourly bar to fetch from Dukascopy, whose XAU/USD feed starts in 2003. Older years come
# from the bundled monthly history (since 1833) and show on the monthly chart only.
HISTORY_SINCE = date.fromisoformat(os.getenv("HISTORY_SINCE", "2003-05-01"))
# Short-timeframe history kept for the chart: minute bars and one-second bars.
MINUTE_DAYS = int(os.getenv("MINUTE_DAYS", "60"))
# Markets other than gold keep fewer minute bars: they take most of the database (one row a minute each).
MARKET_MINUTE_DAYS = int(os.getenv("MARKET_MINUTE_DAYS", "14"))
SECOND_DAYS = int(os.getenv("SECOND_DAYS", "2"))
# Markets other than gold: hourly history from this date. The feed starts each market at a different
# point (2003 for the main currency pairs, around 2012 to 2017 for indices, stocks and crypto); months
# before that are skipped, so asking for more than exists costs only a few empty requests. Markets
# loaded before this setting changed are extended back once (see app.ingest.extend_history).
MARKET_HISTORY_SINCE = date.fromisoformat(os.getenv("MARKET_HISTORY_SINCE", "2003-05-01"))
# Day trading: these markets keep INTRADAY_DAYS of minute bars (instead of MINUTE_DAYS for gold and
# MARKET_MINUTE_DAYS for the rest), so 5- and 15-minute backtests have months to work with. Each
# market adds roughly 1,400 rows a day (about 50 MB a year), so keep the list short.
INTRADAY_SYMBOLS = {s.strip().upper() for s in os.getenv(
    "INTRADAY_SYMBOLS", "XAUUSD,EURUSD,GBPUSD,USDJPY,USA500IDXUSD,USATECHIDXUSD,BTCUSD").split(",") if s.strip()}
INTRADAY_DAYS = int(os.getenv("INTRADAY_DAYS", "180"))
# Which symbols also keep one-second bars (they take the most space).
SECOND_SYMBOLS = {s.strip().upper() for s in os.getenv("SECOND_SYMBOLS", "XAUUSD").split(",") if s.strip()}

# Week 3: news and calendar. Both features stay quiet (empty, no errors) until keys are set.
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
NEWS_MODEL = os.getenv("NEWS_MODEL", "claude-opus-5-5")
# Stream live quotes from Finnhub's websocket (needs FINNHUB_API_KEY and ENABLE_SCHEDULER).
LIVE_PRICES = _bool("LIVE_PRICES", True)
# Most live symbols streamed at once (Finnhub's free plan allows 50).
LIVE_MAX = int(os.getenv("LIVE_MAX", "50"))
NEWS_INTERVAL_MIN = int(os.getenv("NEWS_INTERVAL_MIN", "30"))
# Free weekly calendar feed (ForexFactory's public JSON). Set to "" to rely on the seeded Fed dates only.
CALENDAR_FEED_URL = os.getenv("CALENDAR_FEED_URL", "https://nfs.faireconomy.media/ff_calendar_thisweek.json")

# Week 4: AI assistant. Uses ANTHROPIC_API_KEY; each user gets a fixed number of questions per UTC day.
ASSISTANT_MODEL = os.getenv("ASSISTANT_MODEL", "claude-opus-5-5")
ASSISTANT_DAILY_LIMIT = int(os.getenv("ASSISTANT_DAILY_LIMIT", "20"))
# Claude market briefing: analysis of one market from the site's data, never a signal. Reused per market for
# BRIEFING_CACHE_MINUTES; each user gets BRIEFING_DAILY_LIMIT new ones per UTC day.
BRIEFING_MODEL = os.getenv("BRIEFING_MODEL", "claude-opus-5-5")
BRIEFING_DAILY_LIMIT = int(os.getenv("BRIEFING_DAILY_LIMIT", "10"))
BRIEFING_CACHE_MINUTES = int(os.getenv("BRIEFING_CACHE_MINUTES", "60"))

# Exchange rates for the local gold price (ECB reference rates via Frankfurter, no key needed).
FX_URL = os.getenv("FX_URL", "https://api.frankfurter.dev/v1/latest")

# Account emails and Google sign-in.
# Public address of the site (no trailing slash). Links in emails and the Google redirect use it.
APP_URL = os.getenv("APP_URL", "http://localhost:3000").rstrip("/")
# Email: "resend", "smtp" or "console" (prints the email to the API log; the default with no key).
EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "resend" if os.getenv("RESEND_API_KEY") else "console").strip().lower()
EMAIL_FROM = os.getenv("EMAIL_FROM", "Trading Lab <onboarding@resend.dev>")
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
VERIFY_TOKEN_HOURS = int(os.getenv("VERIFY_TOKEN_HOURS", "48"))
RESET_TOKEN_MINUTES = int(os.getenv("RESET_TOKEN_MINUTES", "60"))
# Sign-in limits (app/ratelimit.py). Failed sign-ins per account and per visitor address within
# LOGIN_WINDOW_MINUTES; sign-ups and reset requests per address per hour. 0 turns a limit off.
LOGIN_WINDOW_MINUTES = int(os.getenv("LOGIN_WINDOW_MINUTES", "15"))
LOGIN_FAILS_PER_EMAIL = int(os.getenv("LOGIN_FAILS_PER_EMAIL", "10"))
LOGIN_FAILS_PER_IP = int(os.getenv("LOGIN_FAILS_PER_IP", "50"))
SIGNUPS_PER_IP_HOUR = int(os.getenv("SIGNUPS_PER_IP_HOUR", "10"))
RESETS_PER_IP_HOUR = int(os.getenv("RESETS_PER_IP_HOUR", "20"))
# Google sign-in stays hidden until both are set. Authorised redirect URI: {APP_URL}/api/auth/google/callback
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET", "")
# Signed-in accounts allowed to see the product metrics page (comma-separated emails).
ADMIN_EMAILS = {e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()}

if COOKIE_SECURE and JWT_SECRET.startswith("dev-only"):
    raise RuntimeError("Set JWT_SECRET to a long random value in production")
