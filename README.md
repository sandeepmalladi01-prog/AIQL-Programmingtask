Here is your **final single-file `README.md` deliverable** — clean, structured, and ready to submit:

---

```md
# Async Data Enrichment Pipeline

## 📌 Overview

This project implements an **asynchronous data enrichment pipeline** exposed via a simple HTTP API.

A user submits a URL via a browser. The server:
- Runs a **3-step pipeline** (Scrape → Parse → Score)
- Executes it **asynchronously (non-blocking)**
- Streams each step’s result **in real-time** back to the browser

---

## ⚙️ Tech Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- HTTPX (async HTTP client)
- BeautifulSoup (HTML parsing)
- asyncio.Queue (pub/sub)
- Server-Sent Events (SSE)

---

## 🧠 Architecture

```

Browser
↓
POST /enrich  → returns job_id immediately
↓
Background Task (Async Pipeline)
↓
Scrape → Parse → Score
↓
Publish events → Queue
↓
GET /stream/{job_id} (SSE)
↓
Real-time updates in browser

````

---

## 🔄 Pipeline Steps

### 1. Scrape
Fetch URL and extract:
- Final URL (after redirects)
- HTTP status
- Page title
- Plain text content

---

### 2. Parse
Analyze content:
- Word count
- Language
- Meta description
- Outbound links (max 10)

---

### 3. Score
Generate score (0–100):
- Based on content quality heuristics
- Returns score + one-line rationale

---

## 🚀 API Endpoints

### POST `/enrich`

Starts enrichment job.

**Request:**
```json
{
  "url": "https://example.com"
}
````

**Response:**

```json
{
  "job_id": "uuid"
}
```

✔ Returns immediately (non-blocking)

---

### GET `/stream/{job_id}`

Streams results using SSE.

**Event format:**

```json
{
  "type": "scrape | parse | score | error | done",
  "data": {...},
  "error": null
}
```

✔ Incremental streaming
✔ Always emits `done`
✔ Errors handled gracefully

---

### GET `/`

Minimal HTML page:

* Accepts URL
* Opens stream
* Displays results live

---

## 📦 Pydantic Models

Strict typing using Pydantic v2:

* `HttpUrl` → validates input URL
* `BaseModel` → enforces schema
* `List`, `Optional` → structured typing

### Models:

* EnrichRequest
* ScrapeResult
* ParseResult
* ScoreResult
* Event
* JobStatus

✔ No raw dict usage in core logic
✔ Strong validation

---

## ⚡ Async Design

* Uses `async/await`
* `POST /enrich` uses BackgroundTasks
* Pipeline runs independently

✔ No blocking I/O
✔ High performance

---

## 🔁 Streaming (SSE)

* Uses `text/event-stream`
* Browser uses `EventSource`
* Events streamed per step

✔ Lightweight alternative to WebSockets

---

## 📬 Queue / Pub-Sub Design

### Selected: `asyncio.Queue`

#### Pros

* Simple
* No external dependencies
* Async-friendly

#### Cons

* Not persistent
* Not distributed

---

### Alternatives Comparison

| Option        | Pros            | Cons           |
| ------------- | --------------- | -------------- |
| asyncio.Queue | Simple, fast    | Not scalable   |
| Redis Pub/Sub | Cross-service   | No persistence |
| Redis Streams | Durable         | More complex   |
| Kafka         | Highly scalable | Heavy setup    |

**Decision:**
Used `asyncio.Queue` for simplicity and fast implementation.

---

## ❗ Error Handling

* Each step wrapped in try/except
* Emits structured error events

```json
{
  "type": "error",
  "error": "error message"
}
```

✔ Pipeline does not crash
✔ Always emits `done`

---

## 🔌 Client Disconnect Handling

* Pipeline continues execution
* Results stored in memory
* Can be retrieved later

---

## ▶️ How to Run

### 1. Clone repo

```bash
git clone <repo-url>
cd <repo>
```

### 2. Create virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run server

```bash
python -m uvicorn main:app --reload
```

### 5. Open browser

```
http://localhost:8000
```

---

## ⚠️ Common Issue

### `zsh: command not found: uvicorn`

Fix:

```bash
python -m uvicorn main:app --reload
```
I have used python3 in my command - you may need to check if you have to use python or python3 depending on your machine
---

## ⚖️ Trade-offs

| Area               | Decision       | Trade-off         |
| ------------------ | -------------- | ----------------- |
| Queue              | asyncio.Queue  | No persistence    |
| Storage            | In-memory      | Lost on restart   |
| Scraping           | BeautifulSoup  | No JS rendering   |
| Language detection | Basic approach | May be inaccurate |

---

## 🚧 Future Improvements

* Redis/Kafka integration
* Persistent DB (PostgreSQL)
* Retry & backoff
* Docker support
* Better UI

---

## ✅ Summary

This project demonstrates:

* Async pipeline execution
* Real-time streaming with SSE
* Strong typing using Pydantic v2
* Fault-tolerant architecture
* Clean and modular design

---

## 👨‍💻 Author

Sandeep Malladi

```

---

If you want, I can next:
- :contentReference[oaicite:0]{index=0}
- :contentReference[oaicite:1]{index=1}
- :contentReference[oaicite:2]{index=2}

Just tell me 👍
```
