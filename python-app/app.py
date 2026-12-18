import os
import socket
import time
import math
from concurrent.futures import ThreadPoolExecutor, as_completed
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "1.0")


def compute_primes_for_seconds(seconds: float) -> int:
    deadline = time.time() + seconds
    candidate = 2
    prime_count = 0
    while time.time() < deadline:
        is_prime = True
        limit = int(math.isqrt(candidate))
        for d in range(2, limit + 1):
            if candidate % d == 0:
                is_prime = False
                break
        if is_prime:
            prime_count += 1
        candidate += 1
    return prime_count


@app.get("/api/message")
def api_message():
    return jsonify({
        "message": "Hello from Python!",
        "application": "Kubernetes homework",
    })


@app.get("/api/info")
def api_info():
    return jsonify({
        "hostname": socket.gethostname(),
        "version": VERSION,
    })


@app.get("/api/compute")
def api_compute():
    start = time.time()
    raw_seconds = request.args.get("seconds", "5")
    try:
        seconds = float(raw_seconds)
    except ValueError:
        seconds = 5.0
    seconds = max(0.0, min(seconds, 15.0))

    result = compute_primes_for_seconds(seconds)
    elapsed = round(time.time() - start, 2)

    return jsonify({
        "hostname": socket.gethostname(),
        "execution time": elapsed,
        "calculation": "prime numbers",
        "result": result,
    })


@app.get("/health")
def health():
    return "OK", 200


def run_load_generator():
    backend_url = os.getenv("BACKEND_URL", "http://python-backend:5000").rstrip("/")
    interval = float(os.getenv("REQUEST_INTERVAL", "1"))
    duration = float(os.getenv("COMPUTE_DURATION", "5"))
    concurrency = int(os.getenv("CONCURRENT_REQUESTS", "3"))

    print(
        f"[load-generator] starting url={backend_url} interval={interval}s "
        f"duration={duration}s concurrency={concurrency}",
        flush=True,
    )

    def send_one(_):
        try:
            resp = requests.get(
                f"{backend_url}/api/compute",
                params={"seconds": duration},
                timeout=30,
            )
            return resp.status_code, resp.text[:120]
        except Exception as exc:
            return "ERROR", str(exc)

    while True:
        with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
            futures = [pool.submit(send_one, i) for i in range(concurrency)]
            for fut in as_completed(futures):
                status, info = fut.result()
                print(f"[load-generator] status={status} detail={info}", flush=True)
        time.sleep(max(0.0, interval))


if __name__ == "__main__":
    mode = os.getenv("APP_MODE", "server").strip().lower()
    if mode == "load-generator":
        run_load_generator()
    else:
        app.run(host="0.0.0.0", port=5000)
