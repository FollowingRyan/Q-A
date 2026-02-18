# SEO Q&A Content Generator

A lightweight web app that turns search queries into ready-to-publish Q&A page content using Claude.

## Features

- **Single query mode** — type any search query and generate a 1-2 paragraph SEO answer instantly
- **Google Search Console import** — upload a GSC query export CSV; browse the full query list (with position data) and generate answers for any query you select
- **One-click copy** — copy the generated answer straight to your clipboard
- **Word & character count** — shown below each answer so you know exactly what you're publishing

## Setup

**1. Clone and install dependencies**
```bash
pip install -r requirements.txt
```

**2. Set your Anthropic API key**
```bash
cp .env.example .env
# Edit .env and add your key:
# ANTHROPIC_API_KEY=sk-ant-...
```

**3. Run the app**
```bash
python app.py
```

Then open `http://localhost:5000` in your browser.

## Google Search Console CSV format

Export from GSC → Performance → Queries → Export (CSV). The tool reads the standard columns:

| Column | Used for |
|---|---|
| Top queries / Query | The search query |
| Position | Displayed in the query list as a ranking hint |
| Clicks / Impressions / CTR | Available as tooltip on the query list |

## Roadmap / Future ideas

- Bulk generation across all CSV queries with export to CSV/HTML
- Direct GSC API connection (no manual export needed)
- HTML page scaffold output (title, meta description, schema markup)
- Edit and save generated answers in-app
