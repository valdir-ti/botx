FROM python:3.9-slim

RUN apt-get update && \
    apt-get install -y git curl telnet && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY start.sh ./

RUN chmod +x /app/start.sh

RUN git --version

EXPOSE 8888 8889