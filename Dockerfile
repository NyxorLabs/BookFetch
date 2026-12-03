FROM python:3.13-slim-trixie@sha256:168d3a5d10f2152f8e8d77b6843ac82c22a846cfefeef7afdf9aa630404e82a7
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
ARG BOOKFETCH_REVISION=unknown
LABEL org.opencontainers.image.title="Nyxor BookFetch" org.opencontainers.image.description="Find. Download. Deliver." \
      org.opencontainers.image.source="https://github.com/NyxorLabs/BookFetch" \
      org.opencontainers.image.version="2.1.0-rc.1" \
      org.opencontainers.image.revision=$BOOKFETCH_REVISION
COPY requirements-server.txt requirements-server-lock.txt .
RUN apt-get update && apt-get upgrade -y --no-install-recommends && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/* \
    && python -m pip install --no-cache-dir -r requirements-server.txt -c requirements-server-lock.txt \
    && python -m pip check \
    && python -m pip uninstall -y pip \
    && python -c "import pathlib, sysconfig, shutil; p=pathlib.Path(sysconfig.get_path('stdlib')) / 'ensurepip'; shutil.rmtree(p) if p.exists() else None" \
    && python -c "import importlib.util; assert importlib.util.find_spec('pip') is None; assert importlib.util.find_spec('ensurepip') is None" \
    && mkdir -p /data /storage && chown 568:568 /data /storage
COPY server/ /app/server/
COPY LICENSE NOTICE.md AUTHORS.md THIRD_PARTY_LICENSES.md /app/licenses/
USER 568:568
EXPOSE 8788
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8788/api/v1/health',timeout=3).close()"]
CMD ["uvicorn","server.app:app","--host","0.0.0.0","--port","8788","--no-proxy-headers","--no-access-log"]
