from flask import Blueprint, request, jsonify
from backend.models.database import get_db_session, ExecutionLog
from backend.utils.logger import get_logger

logger = get_logger('api.logs')
bp = Blueprint('logs', __name__)

@bp.route('/', methods=['GET'])
def get_logs():
    """Get execution logs"""
    db = get_db_session()
    try:
        # Get query parameters
        channel_id = request.args.get('channel_id', type=int)
        limit = request.args.get('limit', default=100, type=int)
        status = request.args.get('status')
        
        # Build query
        query = db.query(ExecutionLog)
        
        if channel_id:
            query = query.filter(ExecutionLog.channel_id == channel_id)
        
        if status:
            query = query.filter(ExecutionLog.status == status)
        
        logs = query.order_by(ExecutionLog.started_at.desc()).limit(limit).all()
        
        return jsonify([log.to_dict() for log in logs])
    
    finally:
        db.close()

@bp.route('/<int:log_id>', methods=['GET'])
def get_log(log_id):
    """Get single log entry"""
    db = get_db_session()
    try:
        log = db.query(ExecutionLog).filter(ExecutionLog.id == log_id).first()
        if not log:
            return jsonify({'error': 'Log not found'}), 404
        return jsonify(log.to_dict())
    finally:
        db.close()

@bp.route('/stats', methods=['GET'])
def get_log_stats():
    """Get execution statistics"""
    db = get_db_session()
    try:
        from sqlalchemy import func
        
        total = db.query(func.count(ExecutionLog.id)).scalar()
        success = db.query(func.count(ExecutionLog.id)).filter(
            ExecutionLog.status == 'success'
        ).scalar()
        failed = db.query(func.count(ExecutionLog.id)).filter(
            ExecutionLog.status == 'failed'
        ).scalar()
        running = db.query(func.count(ExecutionLog.id)).filter(
            ExecutionLog.status == 'running'
        ).scalar()
        
        return jsonify({
            'total': total,
            'success': success,
            'failed': failed,
            'running': running
        })
    
    finally:
        db.close()
