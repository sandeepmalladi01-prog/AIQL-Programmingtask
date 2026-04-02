import httpx
from bs4 import BeautifulSoup
from langdetect import detect
from models import Event, ScrapeResult, ParseResult, ScoreResult
from store import get_queue, update_job, complete_job
import asyncio


async def publish(job_id, event: Event):
    queue = get_queue(job_id)
    await queue.put(event.model_dump())


# -------- Step 1: Scrape --------
async def scrape(url: str):
    async with httpx.AsyncClient(follow_redirects=True, timeout=10) as client:
        res = await client.get(url)
        soup = BeautifulSoup(res.text, "html.parser")

        return ScrapeResult(
            final_url=str(res.url),
            status=res.status_code,
            title=soup.title.string if soup.title else None,
            content=soup.get_text()
        )


# -------- Step 2: Parse --------
def parse(scrape_data: ScrapeResult):
    soup = BeautifulSoup(scrape_data.content, "html.parser")

    words = scrape_data.content.split()
    links = [a.get("href") for a in soup.find_all("a", href=True)][:10]

    return ParseResult(
        word_count=len(words),
        language=detect(scrape_data.content[:1000]) if words else "unknown",
        meta_description=(
            soup.find("meta", attrs={"name": "description"}).get("content")
            if soup.find("meta", attrs={"name": "description"})
            else None
        ),
        outbound_links=links
    )


# -------- Step 3: Score --------
def score(parse_data: ParseResult):
    score = 50

    if parse_data.word_count > 300:
        score += 20
    if parse_data.meta_description:
        score += 10
    if len(parse_data.outbound_links) > 5:
        score += 10

    score = min(score, 100)

    return ScoreResult(
        score=score,
        rationale="Based on content length, metadata, and link richness"
    )


# -------- Pipeline --------
async def run_pipeline(job_id: str, url: str):
    try:
        # SCRAPE
        scrape_res = await scrape(url)
        update_job(job_id, "scrape", scrape_res.model_dump())
        await publish(job_id, Event(type="scrape", data=scrape_res.model_dump()))

        # PARSE
        parse_res = parse(scrape_res)
        update_job(job_id, "parse", parse_res.model_dump())
        await publish(job_id, Event(type="parse", data=parse_res.model_dump()))

        # SCORE
        score_res = score(parse_res)
        update_job(job_id, "score", score_res.model_dump())
        await publish(job_id, Event(type="score", data=score_res.model_dump()))

        complete_job(job_id)
        await publish(job_id, Event(type="done"))

    except Exception as e:
        await publish(job_id, Event(type="error", error=str(e)))
        await publish(job_id, Event(type="done"))