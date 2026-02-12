from flask import Blueprint, jsonify
from backend.models.database import get_db_session, Channel, VideoHistory, ExecutionLog
from backend.utils.config_loader import load_config
from backend.utils.logger import get_logger
from sqlalchemy import func

logger = get_logger('api.system')
bp = Blueprint('system', __name__)

@bp.route('/status', methods=['GET'])
def get_system_status():
    """Get overall system status"""
    db = get_db_session()
    try:
        # Count channels by status
        total_channels = db.query(func.count(Channel.id)).scalar()
        active_channels = db.query(func.count(Channel.id)).filter(
            Channel.status == 'active'
        ).scalar()
        
        # Count total videos
        total_videos = db.query(func.count(VideoHistory.id)).scalar()
        
        # Recent execution stats
        recent_success = db.query(func.count(ExecutionLog.id)).filter(
            ExecutionLog.status == 'success'
        ).scalar()
        
        recent_failed = db.query(func.count(ExecutionLog.id)).filter(
            ExecutionLog.status == 'failed'
        ).scalar()
        
        return jsonify({
            'status': 'running',
            'channels': {
                'total': total_channels,
                'active': active_channels
            },
            'videos': {
                'total': total_videos
            },
            'executions': {
                'success': recent_success,
                'failed': recent_failed
            }
        })
    
    finally:
        db.close()

@bp.route('/config', methods=['GET'])
def get_config():
    """Get system configuration"""
    try:
        config = load_config('config.yaml')
        
        # Return safe config (without sensitive data)
        safe_config = {
            'system': config['system'],
            'scheduler': config['scheduler'],
            'content': config['content']
        }
        
        return jsonify(safe_config)
    
    except Exception as e:
        logger.error(f"Error getting config: {e}")
        return jsonify({'error': str(e)}), 500

@bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})
