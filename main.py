from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import StreamingResponse, HTMLResponse
import uuid
import asyncio

from models import EnrichRequest
from pipeline import run_pipeline
from store import create_job, get_queue

app = FastAPI()


# -------- POST /enrich --------
@app.post("/enrich")
async def enrich(req: EnrichRequest, bg: BackgroundTasks):
    job_id = str(uuid.uuid4())
    create_job(job_id)

    bg.add_task(run_pipeline, job_id, str(req.url))

    return {"job_id": job_id}


# -------- Stream (SSE) --------
@app.get("/stream/{job_id}")
async def stream(job_id: str):

    async def event_generator():
        queue = get_queue(job_id)

        while True:
            event = await queue.get()
            yield f"data: {event}\n\n"

            if event.get("type") == "done":
                break

    return StreamingResponse(event_generator(), media_type="text/event-stream")


# -------- Minimal UI --------
@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <html>
    <body>
        <h2>Data Enrichment</h2>
        <input id="url" placeholder="Enter URL"/>
        <button onclick="start()">Submit</button>
        <pre id="output"></pre>

        <script>
        function start() {
            const url = document.getElementById("url").value;

            fetch("/enrich", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({url})
            })
            .then(res => res.json())
            .then(data => {
                const evtSource = new EventSource(`/stream/${data.job_id}`);

                evtSource.onmessage = function(event) {
                    const output = document.getElementById("output");
                    output.textContent += event.data + "\\n";

                    if (event.data.includes('"type": "done"')) {
                        evtSource.close();
                    }
                };
            });
        }
        </script>
    </body>
    </html>
    """