# AI-Powered Website Knowledge Chatbot using RAG

A local Flask RAG chatbot that scrapes a website, cleans and chunks the text, embeds it with Ollama `nomic-embed-text`, stores vectors in ChromaDB, retrieves relevant chunks, and answers with `qwen3:8b`.

## Features

- Website scraping with BeautifulSoup and Requests
- Text cleaning and recursive chunking
- Local embeddings through Ollama
- Persistent ChromaDB vector storage
- Grounded answers with source citations
- Persistent JSON chat history
- Tailwind-powered responsive chat UI

## Setup

Install and start Ollama, then pull the models:

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
```

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Run the app:

```bash
python run.py
```

Open `http://127.0.0.1:5000`.

## API

`POST /scrape`

```json
{ "url": "https://example.com" }
```

`POST /chat`

```json
{
  "collection": "site_example_com_...",
  "question": "What does this website say about pricing?"
}
```

`GET /history` returns persistent chat history.

`DELETE /history` clears persistent chat history.

## Project Structure

```text
app/
  routes/
  services/
  models/
  utils/
  templates/
  static/
chroma_db/
scraped_data/
uploads/
tests/
```

## Notes

Everything runs locally. The app does not use OpenAI, paid APIs, or cloud inference.
