# Resume Parsing (Django + NLTK + Web Scraping)

A Django REST API that:

- Parses resume text using NLTK (tokenization, POS tagging, NER chunking, keyword extraction)
- Scrapes a given URL and extracts visible text + keywords
- Stores parsed resume results in SQLite for demo purposes

## Tech Stack

- Python
- Django + Django REST Framework
- NLTK
- Requests + BeautifulSoup4 (web scraping)

## Setup (Local)

1. Create/activate a virtual environment
   - `python -m venv .venv`
   - `.venv\\Scripts\\activate` (Windows)

2. Install dependencies
   - `pip install -r requirements.txt`

3. Download NLTK corpora/models (required for parsing)
   - `python manage.py setup_nltk`

4. Run migrations
   - `python manage.py migrate`

5. Start the server
   - `python manage.py runserver`

API base URL: `http://127.0.0.1:8000/api/`

## API Usage

### 1) Parse Resume Text

POST `/api/parse-resume/`

JSON body:

```bash
curl -X POST "http://127.0.0.1:8000/api/parse-resume/" ^
  -H "Content-Type: application/json" ^
  -d "{\"title\":\"Internship Resume\",\"text\":\"John Doe john.doe@email.com LinkedIn: linkedin.com/in/johndoe Python Django nltk\"}"
```

Response contains `entities`, `keywords`, and detected contact details.

### 2) Scrape a URL

POST `/api/scrape/`

```bash
curl -X POST "http://127.0.0.1:8000/api/scrape/" ^
  -H "Content-Type: application/json" ^
  -d "{\"url\":\"https://example.com\"}"
```

Response contains `extracted_text` (truncated) and `keywords`.

## Notes

- For the demo upload, `/api/parse-resume/` supports multipart upload of a text file via the `resume` field.
- PDF parsing can be added later (e.g., with `pdfplumber` or `PyMuPDF`), but it’s not included in this baseline.

