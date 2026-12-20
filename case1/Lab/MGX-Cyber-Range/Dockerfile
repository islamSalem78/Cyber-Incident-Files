FROM python:3.12-slim
WORKDIR /srv/mgx
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && addgroup --system --gid 10001 mgx \
    && adduser --system --uid 10001 --ingroup mgx mgx \
    && mkdir -p /data \
    && chown -R mgx:mgx /data /srv/mgx
COPY app ./app
RUN chown -R mgx:mgx /srv/mgx
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MGX_DATA_DIR=/data
USER 10001:10001
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
