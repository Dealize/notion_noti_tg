FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --user -r requirements.txt

FROM python:3.12-slim

ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY --from=builder /root/.local /root/.local
COPY src/ ./src/
COPY config/ ./config/
COPY .env.example .env

RUN mkdir -p data

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
