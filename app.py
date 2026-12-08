from flask import Flask, jsonify, render_template, request

import answer
from search import Index, load

app = Flask(__name__)
index = Index(load("notes"))


@app.get("/")
def home():
    return render_template("index.html", chunks=len(index.chunks))


@app.post("/ask")
def ask():
    question = str((request.get_json(silent=True) or {}).get("question", "")).strip()[:500]
    if not question:
        return jsonify(error="Type a question first."), 400
    hits = index.search(question)
    if not hits:
        return jsonify(answer="Not in your notes.", sources=[])
    note = None
    try:
        text = answer.generate(question, hits)
    except Exception as e:
        app.logger.error("Model call failed: %s", e)
        text, note = None, "The AI model didn't respond, so here are the matching notes."
    return jsonify(answer=text, note=note,
                   sources=[{"source": c.source, "text": c.text} for _, c in hits])


if __name__ == "__main__":
    app.run(port=5000)
