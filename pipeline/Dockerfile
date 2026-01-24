# FROM python:3.13.11-slim

# # Copy uv binary from official uv image (multi-stage build pattern)
# COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/


# # Set working directory
# WORKDIR /workdir

# # Add virtual environment to PATH so we can use installed packages
# ENV PATH="/workdir/.venv/bin:$PATH"

# # Copy dependency files first (better layer caching)
# COPY "pyproject.toml" "uv.lock" ".python-version" ./


# # Install dependencies from lock file (ensures reproducible builds)
# RUN uv sync --locked

# # Copy application code
# COPY pipeline.py .

# # Set entry point
# ENTRYPOINT [ "python", "pipeline.py" ]


docker run -it --rm \
  -e POSTGRES_USER="root" \
  -e POSTGRES_PASSWORD="root" \
  -e POSTGRES_DB="ny_taxi" \
  -v ny_taxi_postgres_data:/var/lib/postgresql \
  -p 5432:5432 \
  postgres:18