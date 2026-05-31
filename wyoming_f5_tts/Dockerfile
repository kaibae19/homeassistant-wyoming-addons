FROM python:3.13-alpine

WORKDIR /app

RUN pip install --no-cache-dir wyoming==1.9.0 httpx==0.27.2

COPY wyoming_f5_tts/ /app/wyoming_f5_tts/
COPY run.sh /run.sh
RUN chmod a+x /run.sh

ENTRYPOINT ["/run.sh"]
