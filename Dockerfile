FROM lmsysorg/sglang:latest-runtime

RUN pip install --no-cache-dir runpod==1.7.13 requests==2.32.3 httpx==0.28.1
WORKDIR /worker
COPY handler.py entrypoint.sh ./
RUN chmod +x /worker/entrypoint.sh

ENV PORT=30000 \
    CONTEXT_LENGTH=32768 \
    MEM_FRACTION_STATIC=0.90 \
    MAX_RUNNING_REQUESTS=32 \
    MAX_CONCURRENCY=4 \
    CHUNKED_PREFILL_SIZE=8192 \
    STREAM_INTERVAL=1

ENTRYPOINT ["/worker/entrypoint.sh"]
