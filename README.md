# Brand Monitoring Dashboard

A Streamlit dashboard for exploring brand mentions, sentiment, risk, topics, and competitor benchmarks across LinkedIn, X/Twitter, the web, news, and Reddit.

> **Current status:** This repository includes a working, deterministic sample-data mode. Live collection is **not connected yet**: the uploaded package contained a placeholder for the CrewAI/Bright Data integration, not a configured collection workflow or credentials. Sample results are synthetic and must not be presented as real social-media data.

## Features

- Configure a brand, up to four competitors, sources, result count, and a 7/30/90-day window.
- Review a brand-health score, mention count, positive share, high-risk count, and executive summary.
- Filter mentions by source, sentiment, and risk.
- Compare share of voice and average sentiment for competitors (illustrative sample values in demo mode).
- Download a Markdown report and CSV mention export.
- Shared Streamlit theme and reusable UI components.

## Requirements

- Python 3.10+
- pip

## Run locally (Windows PowerShell)

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run brand_monitoring_app.py
```

On macOS/Linux, create and activate the environment with `python3 -m venv .venv` and `source .venv/bin/activate`, then run the same pip and Streamlit commands.

## Data modes

### Sample mode (default)

No API key is required. The app generates repeatable illustrative data from the brand name. It does not query LinkedIn, X, Reddit, news sites, or search engines.

### Live mode (integration work required)

Implement `backend.py::_run_live(settings, on_step)` and return `(mentions, competitors)`. Each mention must be a `backend.Mention` with `platform` (`linkedin`, `x`, `web`, `news`, or `reddit`), `title`, `bullets`, `sentiment` (-1.0 to 1.0), `topics`, `risk` (`low`, `medium`, `high`), and optional `url`. Each competitor dictionary must contain `name`, `mentions`, and `sentiment`.

After implementing and testing a provider, set `BRAND_MONITOR_LIVE=1` in your local environment. The current `_run_live()` intentionally raises `NotImplementedError`; live mode therefore falls back to sample data and displays the integration error until a provider is connected. Configure your own Bright Data collection, CrewAI agents, model endpoint (such as Ollama), and credentials. Respect platform terms, privacy requirements, and applicable law. Never commit API keys.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

## Project structure

```text
brand-monitoring/
├── .streamlit/config.toml
├── tests/test_backend.py
├── .env.example
├── .gitignore
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── backend.py
├── brand_monitoring_app.py
└── ui.py
```

## Security and limitations

- `.env`, `.streamlit/secrets.toml`, tokens, cookies, and credentials must stay local and out of Git.
- Sample data is synthetic and unsuitable for business decisions.
- The brand-health score is an illustrative heuristic, not a validated reputation metric.
- Live collection and AI analysis require a separately configured provider.

## Customization

- `ui.py`: shared styles and visual components.
- `backend.py`: data generation, scoring, and live-provider integration.
- `brand_monitoring_app.py`: dashboard screens, filters, and exports.
