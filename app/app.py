from flask import Flask, jsonify, request, g
from prometheus_client import Counter, Histogram, generate_latest
from time import time
app = Flask(__name__)
REQUESTS = Counter('demo_http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
LATENCY = Histogram('demo_http_request_duration_seconds', 'Request latency')
@app.before_request
def start_timer(): g.started = time()
@app.after_request
def record_metrics(response):
    REQUESTS.labels(request.method, request.path, response.status_code).inc()
    LATENCY.observe(time() - getattr(g, 'started', time()))
    return response
@app.get('/')
def home(): return jsonify(application='Automated CI/CD Demo', status='running', message='Built with Flask, Docker, Jenkins and Kubernetes')
@app.get('/health')
def health(): return jsonify(status='healthy'), 200
@app.get('/ready')
def ready(): return jsonify(status='ready'), 200
@app.get('/metrics')
def metrics(): return generate_latest(), 200, {'Content-Type': 'text/plain; version=0.0.4; charset=utf-8'}
