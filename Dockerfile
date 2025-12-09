FROM python:3.10-slim

ENV PYTHONUNBUFFERED 1

WORKDIR /src

RUN python -m venv venv
ENV PATH="/src/venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt src/ /src/

RUN pip install --upgrade pip && pip install -r requirements.txt

ENTRYPOINT ["python3", "main.py"]