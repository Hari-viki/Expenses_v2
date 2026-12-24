FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY fastapi_backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY django_backend /app/django_backend
COPY fastapi_backend /app/fastapi_backend
ENV PYTHONPATH=/app
EXPOSE 8001
CMD ["uvicorn","fastapi_backend.app.main:app","--host","0.0.0.0","--port","8001"]
