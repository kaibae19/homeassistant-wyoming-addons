FROM python:3.13-alpine

WORKDIR /app

RUN pip install --no-cache-dir wyoming==1.9.0

COPY wyoming_tap/ /app/wyoming_tap/
COPY run.sh /run.sh
RUN chmod a+x /run.sh

ENTRYPOINT ["/run.sh"]
