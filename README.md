# Aether & Arcana

Tarot divination for the modern age. A Flask app with three core features:

1. **Single Card** — draw one card and get an AI-powered witchy interpretation streamed live.
2. **Triad Spread** — draw three cards read together as past, present, and future in one narrative.
3. **Arcana Library** — browse and search all 78 cards of the Major and Minor Arcana, with upright and reversed meanings.
4. **Dive Deeper** — from any card's detail page, stream a concise, in-depth AI study of that one card: symbolism, upright and reversed meanings, and what it means for you now.

Each card has a generated SVG image. Reversed draws show the art upside-down and overlay the reversed meaning text.

## Screenshots

![Home](static/screenshots/home.png)

![Arcana Library](static/screenshots/library.png)

![Single Card reading](static/screenshots/one-card.png)

![Triad Spread reading](static/screenshots/three-card.png)

![Card detail — The Fool](static/screenshots/card-detail.png)

![Card detail — Dive deeper](static/screenshots/card-dive-deeper.png)

![Card detail — in-depth reading](static/screenshots/card-deep-dive.png)

## Run

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure the Anthropic API token (see below).

4. Start Flask locally:

```bash
python app.py
```

5. Start with Gunicorn for production-style deployment:

```bash
gunicorn app:app
```

6. Open http://127.0.0.1:8000

## AI readings

Readings stream from Anthropic Claude (`claude-haiku-5-5`). Set an `ANTHROPIC_TOKEN` environment variable, or add it to a local `.env` file (loaded automatically via `python-dotenv`):

```
ANTHROPIC_TOKEN=sk-ant-...
```

Without a token the reading pages still render, but the interpretation endpoint returns a friendly "reader unavailable" message instead of streaming text.

Reading behavior is driven by editable prompt files in `prompts/`:

- `reading_system.md` — the reader's system voice
- `one_card_user.md` — the single-card prompt
- `three_card_user.md` — the triad spread prompt
- `deep_card_user.md` — the in-depth single-card study ("Dive deeper")

The system prompt is sent with a prompt-caching breakpoint (`cache_control`), and each reading logs its input, cache-write, cache-read, and output token counts. Claude Haiku 5.5 only caches prefixes of 512+ tokens, so `cache_read` stays at 0 until the system prompt grows past that size.

## SEO

Every page sets a description, a canonical URL, and Open Graph/Twitter tags. Card pages add JSON-LD (`Article` + `BreadcrumbList`), the home page adds a `WebSite` entry, and debug and error pages are `noindex`. `/robots.txt` keeps crawlers out of `/api/` and `/debug/` and points them at `/sitemap.xml`, which lists the core pages and all 78 cards.

## Tests

```bash
python -m pytest
```

## Card art

Each card renders from an SVG under `static/cards`. Selected FreeSVG source URLs are recorded in `data/freesvg_card_sources.json`.
