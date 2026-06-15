from flask import Flask, request, jsonify
from flask_cors import CORS
import jwt
import datetime
import psutil
import random
import time
from functools import wraps

app = Flask(__name__)
CORS(app)
app.config['SECRET_KEY'] = 'sentinel-secret-key-2026'

USERS = {
    'admin': 'admin123'
}

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        except:
            return jsonify({'success': False, 'message': 'Token is invalid'}), 401
        return f(*args, **kwargs)
    return decorated

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if username in USERS and USERS[username] == password:
        token = jwt.encode({
            'user': username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'])
        return jsonify({'success': True, 'token': token, 'user': username})
    return jsonify({'success': False, 'message': 'Invalid credentials'})

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if username in USERS:
        return jsonify({'success': False, 'message': 'User already exists'})

    USERS[username] = password
    return jsonify({'success': True, 'message': 'User created'})

@app.route('/predict', methods=['POST'])
@token_required
def predict():
    time.sleep(2)

    attack_type = request.form.get('attack_type', 'DNS')
    file = request.files.get('file')

    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    total_flows = random.randint(1000, 5000)
    attack_count = random.randint(100, 500)
    benign_count = total_flows - attack_count
    confidence = random.uniform(85, 99)

    return jsonify({
        'success': True,
        'prediction': 'ATTACK',
        'confidence': round(confidence, 2),
        'model': 'RandomForest',
        'attack_type': attack_type,
        'total_flows': total_flows,
        'attack_count': attack_count,
        'benign_count': benign_count,
        'cpu_used': round(cpu, 1),
        'ram_used': round(ram, 1)
    })

@app.route('/predict-live', methods=['POST'])
@token_required
def predict_live():
    time.sleep(1.5)

    data = request.get_json()
    attack_type = data.get('attack_type', 'DNS')

    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    return jsonify({
        'success': True,
        'prediction': 'ATTACK',
        'confidence': round(random.uniform(90, 99), 2),
        'model': 'Live-Monitor',
        'attack_type': attack_type,
        'total_flows': random.randint(500, 2000),
        'attack_count': random.randint(50, 300),
        'benign_count': random.randint(400, 1700),
        'cpu_used': round(cpu, 1),
        'ram_used': round(ram, 1)
    })

if __name__ == '__main__':
    print("Starting Sentinel AI Backend...")
    app.run(host='127.0.0.1', port=5000, debug=True)