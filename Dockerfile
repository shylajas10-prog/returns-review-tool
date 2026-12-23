# Start from a small computer that already has Python 3.12
FROM python:3.12-slim
# Work inside a folder called /app
WORKDIR /app
# Copy the shopping list first, then install from it
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Keep the embedding model inside the box, and download it now
ENV FASTEMBED_CACHE_PATH=/app/.models
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-en-v1.5')"
# Copy the rest of your project
COPY . .
# Start the website. One worker saves memory
CMD exec gunicorn --workers 1 --threads 2 --timeout 120 --bind 0.0.0.0:${PORT:-8000} app.main:app