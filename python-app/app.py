import os
import socket
import time
import math
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_VERSION = os.environ.get('APP_VERSION', '1.0')
hostname = os.environ.get('HOSTNAME') or socket.gethostname()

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
    
    return jsonify({
        'status': 'TODO'
    })

