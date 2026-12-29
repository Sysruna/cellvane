# SPDX-License-Identifier: Apache-2.0
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN useradd --create-home --uid 1000 cellvane
WORKDIR /app
COPY cellvane ./cellvane
COPY manifest ./manifest
COPY llms.txt ./llms.txt
COPY schemas ./schemas
USER cellvane
EXPOSE 8801
HEALTHCHECK --interval=15s --timeout=5s --retries=3 CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8801/health', timeout=3)"
CMD ["python3", "-m", "cellvane.cli", "serve", "--host", "0.0.0.0", "--port", "8801"]
