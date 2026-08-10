from celery import Celery

celery = Celery(
    "trekking",
    broker = "redis://localhost:6379/0", # store jobs
    backend = "redis://localhost:6379/1", # store results
    include = ["backend.tasks.send_email"]
)