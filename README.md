# Too Many Tabs Fixer

Paste a list of URLs and get a clean, clustered digest. AI reads, summarises, and groups each tab by topic so you can confidently close everything.

## How It Works

1. Paste your URLs into the input box, one per line
2. The app scrapes each webpage and extracts the main content
3. Groq AI summarises each page individually (Map step)
4. AI then clusters all summaries by topic (Reduce step)
5. You get a clean grouped digest of all your tabs

## Core Concepts

**Web Scraping** — BeautifulSoup extracts clean readable text from raw HTML, removing scripts, styles, and navigation elements.

**Context Window Management** — Each webpage is trimmed to 3000 characters before being sent to the AI. This prevents hitting token limits and keeps responses fast.

**Map-Reduce Summarisation** — Each URL is summarised independently (Map), then all summaries are sent together for topic clustering (Reduce). This is the same pattern used in production RAG systems.

## Tech Stack

- Flask — Python web framework
- Groq API — Llama 3.3 70B for summarisation and clustering
- BeautifulSoup4 — HTML parsing and web scraping
- Requests — HTTP client for fetching webpages
- Python dotenv — environment variable management

## Getting Started

### 1. Clone the repository
```
git clone https://github.com/Sachi1312/too-many-tabs.git
cd too-many-tabs
```

### 2. Install dependencies
```
pip install flask groq requests beautifulsoup4 python-dotenv
```

### 3. Create .env file
```
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the app
```
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Project Structure
```
too-many-tabs/
├── app.py              # Flask backend, scraping, and AI logic
├── templates/
│   └── index.html      # Frontend UI
├── .env                # API keys (never commit this)
├── .gitignore
└── README.md
```

## Limitations

- Maximum 10 URLs per request to avoid rate limits
- Some websites block scraping and will return limited content
- Local file paths and login-protected pages cannot be scraped


