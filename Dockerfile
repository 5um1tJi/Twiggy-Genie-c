
FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/data /app/seed
COPY data/seed/twiggy.db /app/seed/twiggy.db

EXPOSE 10000

CMD ["sh", "-c", "mkdir -p /app/data && if [ ! -f /app/data/twiggy.db ]; then cp /app/seed/twiggy.db /app/data/twiggy.db; fi && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
