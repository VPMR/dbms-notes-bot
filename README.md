# DBMS Notes Bot

Ask a question, get an answer from your own notes, with the source. A small RAG (retrieval-augmented generation) project in Python.

## Run it

    pip install -r requirements.txt
    python app.py

Open http://localhost:5000. Put your own `.pdf`, `.md` or `.txt` notes in `notes/` and restart. Scanned PDFs with no selectable text won't work.

Without an AI model, it shows the matching notes. For written answers, do one of these before starting:

- **Free, on your laptop:** install [Ollama](https://ollama.com), download a model, and set `OLLAMA_MODEL` to its name.
- **Claude API (paid):** set `ANTHROPIC_API_KEY`. Never commit the key.

## How it works

1. `search.py` cuts the notes into chunks and ranks them with BM25.
2. `answer.py` sends the best 3 chunks to the model: "answer only from these".
3. `app.py` is the web page.

## Results

`python evaluate.py` on the sample notes:

| Check | Score |
|---|---|
| Right section first | 16/18 |
| Right section in top 3 | 18/18 |
| Off-topic question refused | 3/4 |

The questions and notes are small and were written together, so expect lower scores on real notes. BM25 matches words, not meaning; embeddings would be the next step.

Tests: `python -m pytest`
