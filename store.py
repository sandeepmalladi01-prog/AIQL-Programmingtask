import asyncio
from typing import Dict
from models import JobStatus

jobs: Dict[str, JobStatus] = {}
queues: Dict[str, asyncio.Queue] = {}


def create_job(job_id: str):
    jobs[job_id] = JobStatus(
        job_id=job_id,
        status="running",
        results={}
    )
    queues[job_id] = asyncio.Queue()


def get_queue(job_id: str):
    return queues[job_id]


def update_job(job_id: str, key: str, value):
    jobs[job_id].results[key] = value


def complete_job(job_id: str):
    jobs[job_id].status = "completed"


def fail_job(job_id: str):
    jobs[job_id].status = "failed"