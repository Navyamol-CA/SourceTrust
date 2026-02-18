# SourceTrust

SourceTrust evaluates the credibility of an online information source (news site/blog) by analyzing source-level content behavior.

## Project structure

- `ml_service/` - Flask backend + ML utilities
- `frontend/` - React frontend
- `data/` - raw data and train data

## Requirements (backend)

Make sure you have Python 3.11+ (or 3.8+).

Install dependencies:

```bash
python -m venv venv
venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

Model files can live in either project root or `ml_service/`:
- `model.pkl` or `ml_service/model.pkl`
- `vectorizer.pkl` or `ml_service/vectorizer.pkl`

These are required for `predict` and `source_score` endpoints.

## Run backend

From project root:

```bash
python ml_service/app.py
```

The Flask server will run on `http://127.0.0.1:5000` by default.

Available endpoints:
- POST `/predict` with `{ "text": "..." }` -> single content prediction
- POST `/source_score` with `{ "contents": ["post1", "post2", ...] }` -> aggregate credibility
- POST `/source_url` with `{ "url": "https://example.com", "max_posts": 5 }` -> scrape latest posts from a source and return aggregated credibility

Example curl call:

```bash
curl -X POST -H "Content-Type: application/json" -d "{\"url\": \"https://example.com\"}" http://127.0.0.1:5000/source_url
```

## Frontend


```bash
cd frontend
npm install
npm start
```

The React app runs at `http://localhost:3000` and calls the backend at `http://127.0.0.1:5000` (CORS enabled).
The UI focuses on URL input and calls `/source_url`.

## Notes & Troubleshooting

- If scraping a site fails or returns no posts, check the site (some sites block scrapers) or increase `max_posts`.
- The scraper (`ml_service/scraper.py`) uses simple heuristics (article tags, headers, paragraph blocks). It aims to be robust but is intentionally simple for the project scope.
- Keep the project simple and suitable for a demonstration / viva.
