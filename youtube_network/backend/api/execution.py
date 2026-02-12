from flask import Blueprint, request, jsonify, current_app
from backend.core.executor import ChannelExecutor
from backend.utils.config_loader import load_config
from backend.utils.logger import get_logger

logger = get_logger('api.execution')
bp = Blueprint('execution', __name__)

@bp.route('/channel/<int:channel_id>', methods=['POST'])
def execute_channel(channel_id):
    """Execute content creation for a single channel"""
    try:
        config = load_config('config.yaml')
        
        # Get socketio from app context if available
        socketio = getattr(current_app, 'socketio', None)
        
        executor = ChannelExecutor(config, socketio)
        
        # Execute in background
        executor.execute_channel_async(channel_id, job_type='manual')
        
        return jsonify({
            'message': f'Execution started for channel {channel_id}',
            'status': 'running'
        })
    
    except Exception as e:
        logger.error(f"Error executing channel: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/all', methods=['POST'])
def execute_all_channels():
    """Execute content creation for all active channels"""
    try:
        config = load_config('config.yaml')
        
        # Get socketio from app context if available
        socketio = getattr(current_app, 'socketio', None)
        
        executor = ChannelExecutor(config, socketio)
        
        # Execute in background thread
        import threading
        thread = threading.Thread(
            target=executor.execute_all_active_channels,
            args=('manual',)
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'message': 'Execution started for all active channels',
            'status': 'running'
        })
    
    except Exception as e:
        logger.error(f"Error executing all channels: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/status', methods=['GET'])
def get_execution_status():
    """Get current execution status"""
    # This is a placeholder - in production, you'd track running jobs
    return jsonify({
        'status': 'idle',
        'running_jobs': []
    })
