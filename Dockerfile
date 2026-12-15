# MarketingOps v2 — container image (Session 9).
#
#   docker build -t lowcode-app .                     # the production image
#   docker build --target test -t lowcode-app-test .  # the code plus ruff, pytest, bandit
#
# Three stages: "build" installs the packages, "test" adds the quality tools
# and is never deployed, "runtime" is the small image that runs the app.
# "runtime" is last on purpose: a plain `docker build` builds the last stage.

# --- build: install the app's packages into a virtual environment ---------
FROM python:3.12-slim AS build
WORKDIR /app
RUN python -m venv /venv
ENV PATH="/venv/bin:$PATH"
# Requirements before the code: this slow layer is reused until they change.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- test: the same packages plus the quality gates (Lab 2) ---------------
FROM build AS test
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt bandit==1.9.4
COPY . .
RUN useradd appuser && chown -R appuser /app
USER appuser
CMD ["sh", "-c", "ruff check . && pytest -q && bandit -r . -x ./tests,./experiments -ll"]

# --- runtime: only the packages and the code, run by a non-root user -------
FROM python:3.12-slim AS runtime
ENV PATH="/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DATABASE_PATH=/data/marketingops_v2.db
RUN useradd --create-home appuser \
    && mkdir /data \
    && chown appuser:appuser /data
WORKDIR /app
COPY --from=build /venv /venv
COPY . .
USER appuser
# The SQLite file lives here; docker-compose.yml mounts a named volume on it.
VOLUME ["/data"]
EXPOSE 5000
# First start on an empty volume: create the fictional demo database (with its
# test accounts), then hand over to gunicorn. 0.0.0.0, not 127.0.0.1: the
# container's own loopback cannot be reached from outside it.
CMD ["sh", "-c", "[ -f \"$DATABASE_PATH\" ] || python scripts/generate_shop_data.py; exec gunicorn --bind 0.0.0.0:5000 --workers 2 'app:create_app()'"]
