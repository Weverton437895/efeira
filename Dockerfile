# ---------- Etapa 1: instala dependências ----------
FROM python:3.12-slim AS deps
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------- Etapa 2: imagem final enxuta ----------
FROM python:3.12-slim
LABEL org.opencontainers.image.title="e-feira" \
      org.opencontainers.image.description="é Feira! – feiras livres de Praia Grande"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8000

WORKDIR /app
COPY --from=deps /install /usr/local
COPY app ./app
COPY wsgi.py .

# Não roda como root
RUN useradd --create-home --uid 1000 efeira
USER efeira

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health').status==200 else 1)"

CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT} --workers 2 --access-logfile - wsgi:app"]
