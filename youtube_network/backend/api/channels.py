from flask import Blueprint, request, jsonify
from backend.models.database import get_db_session, Channel
from backend.utils.logger import get_logger

logger = get_logger('api.channels')
bp = Blueprint('channels', __name__)

@bp.route('/', methods=['GET'])
def get_channels():
    """Get all channels"""
    db = get_db_session()
    try:
        channels = db.query(Channel).all()
        return jsonify([c.to_dict() for c in channels])
    finally:
        db.close()

@bp.route('/<int:channel_id>', methods=['GET'])
def get_channel(channel_id):
    """Get single channel"""
    db = get_db_session()
    try:
        channel = db.query(Channel).filter(Channel.id == channel_id).first()
        if not channel:
            return jsonify({'error': 'Channel not found'}), 404
        return jsonify(channel.to_dict())
    finally:
        db.close()

@bp.route('/', methods=['POST'])
def create_channel():
    """Create new channel"""
    data = request.json
    
    if not data.get('name') or not data.get('niche'):
        return jsonify({'error': 'Name and niche are required'}), 400
    
    db = get_db_session()
    try:
        # Check if channel name already exists
        existing = db.query(Channel).filter(Channel.name == data['name']).first()
        if existing:
            return jsonify({'error': 'Channel name already exists'}), 400
        
        channel = Channel(
            name=data['name'],
            niche=data['niche'],
            youtube_channel_id=data.get('youtube_channel_id'),
            status=data.get('status', 'active'),
            daily_quota=data.get('daily_quota', 1),
            config=data.get('config', {})
        )
        
        db.add(channel)
        db.commit()
        
        logger.info(f"Created channel: {channel.name}")
        return jsonify(channel.to_dict()), 201
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating channel: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@bp.route('/<int:channel_id>', methods=['PUT'])
def update_channel(channel_id):
    """Update channel"""
    data = request.json
    
    db = get_db_session()
    try:
        channel = db.query(Channel).filter(Channel.id == channel_id).first()
        if not channel:
            return jsonify({'error': 'Channel not found'}), 404
        
        # Update fields
        if 'name' in data:
            channel.name = data['name']
        if 'niche' in data:
            channel.niche = data['niche']
        if 'youtube_channel_id' in data:
            channel.youtube_channel_id = data['youtube_channel_id']
        if 'status' in data:
            channel.status = data['status']
        if 'daily_quota' in data:
            channel.daily_quota = data['daily_quota']
        if 'config' in data:
            channel.config = data['config']
        
        db.commit()
        
        logger.info(f"Updated channel: {channel.name}")
        return jsonify(channel.to_dict())
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating channel: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@bp.route('/<int:channel_id>', methods=['DELETE'])
def delete_channel(channel_id):
    """Delete channel"""
    db = get_db_session()
    try:
        channel = db.query(Channel).filter(Channel.id == channel_id).first()
        if not channel:
            return jsonify({'error': 'Channel not found'}), 404
        
        channel_name = channel.name
        db.delete(channel)
        db.commit()
        
        logger.info(f"Deleted channel: {channel_name}")
        return jsonify({'message': 'Channel deleted'})
    
    except Exception as e:
        db.rollback()
        logger.error(f"Error deleting channel: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@bp.route('/<int:channel_id>/videos', methods=['GET'])
def get_channel_videos(channel_id):
    """Get videos for a channel"""
    db = get_db_session()
    try:
        from backend.models.database import VideoHistory
        
        channel = db.query(Channel).filter(Channel.id == channel_id).first()
        if not channel:
            return jsonify({'error': 'Channel not found'}), 404
        
        videos = db.query(VideoHistory).filter(
            VideoHistory.channel_id == channel_id
        ).order_by(VideoHistory.published_at.desc()).limit(50).all()
        
        return jsonify([v.to_dict() for v in videos])
    finally:
        db.close()
