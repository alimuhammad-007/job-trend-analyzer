# ── Stage 1: dependencies ─────────────────────────────────────────────────
FROM python:3.12-slim AS deps

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ libpq-dev curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# 1. Pip ko upgrade karein
# 2. Timeout 1000 seconds (16 min) set karein aur 10 baar retry ka option dein
# 3. Mirror server (optional) ka use karein agar default slow ho
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --user --default-timeout=1000 --retries=10 -r requirements.txt

# Spacy model ko alag layer mein download karein taake agar ye fail ho, 
# toh pip install dobara na karna pade
RUN python -m spacy download en_core_web_sm

# ── Stage 2: production ────────────────────────────────────────────────────
FROM python:3.12-slim AS production

WORKDIR /app

# Non-root user setup
RUN addgroup --system app && adduser --system --group app

# Copy dependencies from deps stage
COPY --from=deps /root/.local /home/app/.local
# Copy app code
COPY --chown=app:app . .

# Environment path set karein
ENV PATH=/home/app/.local/bin:$PATH
ENV PYTHONPATH=/home/app/.local/lib/python3.12/site-packages

# Create data directories
RUN mkdir -p data/raw data/processed data/exports reports logs \
    && chown -R app:app data reports logs

USER app

EXPOSE 8000

# Docker build process visual representation


HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]