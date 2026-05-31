FROM python:3.13-alpine

WORKDIR /app

RUN pip install --no-cache-dir wyoming==1.9.0

COPY wyoming_piper_preproc/ /app/wyoming_piper_preproc/
COPY pronunciations-piper.csv /app/pronunciations-piper.csv
COPY run.sh /run.sh
RUN chmod a+x /run.sh

ENTRYPOINT ["/run.sh"]
