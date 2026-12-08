import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

import answer
import app as web
import evaluate
from search import Chunk, Index, load, split


@pytest.fixture(autouse=True)
def no_model(monkeypatch):
    for k in ("OLLAMA_MODEL", "ANTHROPIC_API_KEY"):
        monkeypatch.delenv(k, raising=False)


def test_search_quality():
    first, top3, refused = evaluate.run()
    assert first >= 15 and top3 >= 17 and refused >= 3


def test_long_text_is_fully_covered():
    toks = [f"w{i}" for i in range(500)]
    got = " ".join(c.text for c in split(" ".join(toks), "x")).split()
    assert set(got) == set(toks)


def test_reads_pdf(tmp_path):
    text = b"BT /F1 12 Tf 20 100 Td (Relational algebra has projection) Tj ET"
    objs = [b"<</Type/Catalog/Pages 2 0 R>>", b"<</Type/Pages/Kids[3 0 R]/Count 1>>",
            b"<</Type/Page/Parent 2 0 R/MediaBox[0 0 300 200]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>",
            b"<</Length %d>>stream\n%s\nendstream" % (len(text), text),
            b"<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>"]
    pdf, at = b"%PDF-1.4\n", []
    for i, o in enumerate(objs, 1):
        at.append(len(pdf))
        pdf += b"%d 0 obj%s endobj\n" % (i, o)
    x = len(pdf)
    pdf += b"xref\n0 6\n0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % a for a in at)
    pdf += b"trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF" % x
    (tmp_path / "unit1.pdf").write_bytes(pdf)
    score, chunk = Index(load(tmp_path)).search("projection")[0]
    assert chunk.source == "unit1.pdf, page 1" and "Relational" in chunk.text


def test_empty_notes():
    assert Index([]).search("anything") == []


def test_web_without_model():
    c = web.app.test_client()
    d = c.post("/ask", json={"question": "what is a dirty read"}).json
    assert d["answer"] is None and "uncommitted" not in d["sources"][0]["source"]
    assert c.post("/ask", json={"question": "cricket score"}).json["answer"] == "Not in your notes."
    assert c.post("/ask", data="junk").status_code == 400
    assert c.get("/").status_code == 200


def test_model_gets_the_notes(monkeypatch):
    seen = {}

    class Fake(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.update(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'{"message":{"content":"Answer [1]"}}')

        def log_message(self, *a): pass

    s = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    monkeypatch.setenv("OLLAMA_MODEL", "m")
    monkeypatch.setenv("OLLAMA_URL", f"http://127.0.0.1:{s.server_port}")
    assert answer.generate("q?", [(1, Chunk("u.md", "Locks block"))]) == "Answer [1]"
    assert "Locks block" in seen["messages"][1]["content"]
    s.shutdown()


def test_broken_model_still_shows_notes(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", "m")
    monkeypatch.setenv("OLLAMA_URL", "http://127.0.0.1:9")
    d = web.app.test_client().post("/ask", json={"question": "what is deadlock"}).json
    assert d["note"] and d["sources"]
