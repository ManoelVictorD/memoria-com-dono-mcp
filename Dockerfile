FROM python:3.15-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 appuser
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
COPY data ./data
RUN pip install --no-cache-dir --no-deps . && chown -R appuser /app
USER appuser
EXPOSE 4175
HEALTHCHECK --interval=30s --timeout=5s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:4175/healthz', timeout=4)"
ENV MEMORIA_TOKENS=
CMD ["memoria-com-dono-mcp", "--transporte", "http", "--host", "0.0.0.0", "--porta", "4175"]
