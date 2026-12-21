FROM mcr.microsoft.com/playwright/python:v1.58.0-noble

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

RUN pip install --no-cache-dir mcp==2.3.0 playwright==1.58.0
WORKDIR /app
COPY server.py .
USER pwuser
ENTRYPOINT ["python", "/app/server.py"]
