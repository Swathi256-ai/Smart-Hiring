# Candidate Name Extractor - Backend

FastAPI backend for extracting candidate names from resume files.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Download spaCy language model (optional, for enhanced NLP):
```bash
python -m spacy download en_core_web_sm
```

3. Run the server:
```bash
python run.py
```

The API will be available at `http://localhost:5001`

## API Endpoints

- `GET /` - Health check
- `GET /api/health` - Health check
- `POST /api/extract-names` - Extract names from uploaded files (returns JSON)
- `POST /api/extract-names/download-csv` - Extract names and download as CSV

## Supported File Formats

- PDF (.pdf)
- DOCX (.docx)
- TXT (.txt)
- CSV (.csv)

## Architecture

- **MVC Pattern**: Models, Views (Routes), Controllers
- **Services**: File parsing and name extraction logic
- **Models**: Pydantic models for request/response validation

