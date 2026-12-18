import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from app import app

def test_home():
    r = app.test_client().get('/')
    assert r.status_code == 200 and r.json['status'] == 'running'
def test_health():
    assert app.test_client().get('/health').json['status'] == 'healthy'
def test_ready():
    assert app.test_client().get('/ready').status_code == 200
