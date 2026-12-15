import os
import socket
import time
import math
import logging
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, jsonify, request
import requests

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

APP_VERSION = os.environ.get('APP_VERSION', '1.0')
hostname = os.environ.get('HOSTNAME') or socket.gethostname()



# ----- SERVER MODE -----

@app.route('/api/message', methods=['GET'])
def get_message():
    return jsonify({
        'message': 'Hello from Python!',
        'application': 'Kubernetes homework'
    })


@app.route('/api/info', methods=['GET'])
def get_info():
    return jsonify({
        'hostname': hostname,
        'app_version': APP_VERSION
    })


@app.route('/api/compute', methods=['GET'])
def compute():
    seconds_arg = request.args.get('seconds', default=3)
    try:
        seconds = int(seconds_arg)
    except ValueError:
        return jsonify({'error': 'Invalid seconds parameter'}), 400

    start_time = time.perf_counter()
    max_time_limit = max(0, min(seconds, 15))

    primes = []
    num = 2
    while time.perf_counter() - start_time < max_time_limit:
        is_prime = True
        for i in range(2, int(math.sqrt(num))+1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            primes.append(num)
        num += 1

    execution_time = round(time.perf_counter() - start_time, 8)
    return jsonify({
        "hostname": hostname,
        "execution_time": execution_time,
        "calculation": "prime numbers",
        "count_result": len(primes)
    })


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'}), 200



# ----- LOAD GENERATOR MODE -----

def send_request(url):
    try:
        response = requests.get(url, timeout=10)
        return response.status_code
    except requests.RequestException as e:
        logging.error(f"Request to {url} failed: {e}")
        return None

def generate_load():
    backend_url = os.environ.get('BACKEND_URL', 'http://python-backend:5888')
    seconds = int(os.environ.get('COMPUTE_DURATION', 5))
    concurrency = int(os.environ.get('CONCURRENCY_REQUESTS', 3))
    interval = float(os.environ.get('REQUEST_INTERVAL', 1))

    url = f"{backend_url}/api/compute?seconds={seconds}"
    logging.info(f"Generating load to: {url}")

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        while True:
            futures = [executor.submit(send_request, url) for _ in range(concurrency)]
            for future in futures:
                status_code = future.result()
                if status_code is not None:
                    logging.info(f"Request completed with status code: {status_code}")
            time.sleep(interval)




if __name__ == '__main__':
    mode = os.environ.get('APP_MODE', 'server')
    if mode == 'load-generator':
        logging.info("Starting in load generator mode...")
        generate_load()
    else:
        logging.info("Starting in server mode...")
        app.run(host='0.0.0.0', port=5000)