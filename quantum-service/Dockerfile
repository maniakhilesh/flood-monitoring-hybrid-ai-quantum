FROM python:3.11-slim

WORKDIR /app

# Install dependencies before copying source to maximise Docker layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8001

# Pure-Python healthcheck — curl is not present in python:3.11-slim.
# qiskit-aer imports take ~20-40s on first load; start_period prevents
# premature unhealthy marking during that initialisation window.
HEALTHCHECK --interval=10s --timeout=5s --start-period=60s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8001/health')" || exit 1

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
