# Build context: repo kokunden (bkz. docker-compose.yml) -- ml/ ve backend/
# ayni image icine kopyalaniyor ki case_store.py'nin "ml/ backend'in
# yaninda bir siblings dizin" varsayimi container icinde de dogru olsun.
FROM python:3.11-slim

WORKDIR /app/backend

COPY ml/requirements.txt /app/ml/requirements.txt
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/ml/requirements.txt -r /app/backend/requirements.txt

COPY ml /app/ml
COPY backend /app/backend

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
