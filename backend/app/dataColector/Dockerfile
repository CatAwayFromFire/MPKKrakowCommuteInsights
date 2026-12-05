FROM python:3.12.16-slim

WORKDIR /app

COPY requirements.txt ./

RUN pip install -r requirements.txt

COPY . .

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1

CMD ["bash", "-c", "python -m protobuff & python -m static & wait -n; exit $?"]
