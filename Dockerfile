# Diverse-futures web app: FastAPI front + FBI/SMT solver behind a job
# queue. All state (jobs db, results, GDELT cache, cookie secret) lives
# under /srv/data — mount a volume there.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /srv

# git: two dependencies install from GitHub pins
RUN apt-get update \
    && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install -r requirements.txt \
    && pip install "behaviour-planning-smt @ git+https://github.com/MFaisalZaki/pyBehaviourPlanningSMT.git@991b69f9f35a6ee75f59532e4f78ea620e2a3271"

COPY src/ src/
COPY app/ app/

# gallery stays fresh: today's preset briefings are enqueued hourly-checked
ENV PRESET_REFRESH=daily

VOLUME /srv/data
EXPOSE 8000

CMD ["uvicorn", "app.web:app", "--host", "0.0.0.0", "--port", "8000"]
