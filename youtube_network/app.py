import os
import sys
from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO
from backend.core.scheduler import init_scheduler
from backend.api import channels, execution, logs, system
from backend.models.database import init_db
from backend.utils.logger import setup_logging
from backend.utils.config_loader import load_config

# Load configuration
config = load_config('config.yaml')

# Initialize Flask app
app = Flask(__name__, static_folder='frontend', static_url_path='')
app.config['SECRET_KEY'] = os.urandom(24)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Setup logging
logger = setup_logging(config)

# Initialize database
init_db(config['database']['path'])

# Register API blueprints
app.register_blueprint(channels.bp, url_prefix='/api/channels')
app.register_blueprint(execution.bp, url_prefix='/api/execution')
app.register_blueprint(logs.bp, url_prefix='/api/logs')
app.register_blueprint(system.bp, url_prefix='/api/system')

# Initialize scheduler
scheduler = init_scheduler(config, socketio)

@app.route('/')
def index():
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def static_files(path):
    try:
        return send_from_directory('frontend', path)
    except:
        return send_from_directory('frontend', 'index.html')

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("YouTube Network Manager - Starting")
    print("=" * 60)
    print(f"Dashboard: http://{config['server']['host']}:{config['server']['port']}")
    print("=" * 60)
    
    socketio.run(
        app,
        host=config['server']['host'],
        port=config['server']['port'],
        debug=config['server']['debug'],
        allow_unsafe_werkzeug=True
    )
