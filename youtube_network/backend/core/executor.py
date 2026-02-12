from datetime import datetime
from backend.core.content_pipeline import ContentPipeline
from backend.models.database import get_db_session, Channel, ExecutionLog
from backend.utils.logger import get_logger
import time
import threading

logger = get_logger('executor')

class ChannelExecutor:
    def __init__(self, config, socketio=None):
        self.config = config
        self.socketio = socketio
        self.pipeline = ContentPipeline(config)
        self.running_jobs = {}
    
    def execute_channel(self, channel_id, job_type='manual'):
        """
        Execute content creation for a single channel
        """
        db = get_db_session()
        try:
            channel = db.query(Channel).filter(Channel.id == channel_id).first()
            if not channel:
                raise Exception(f"Channel {channel_id} not found")
            
            if channel.status != 'active':
                logger.warning(f"Channel {channel.name} is {channel.status}, skipping")
                return None
            
            # Create execution log
            log = ExecutionLog(
                channel_id=channel.id,
                job_type=job_type,
                status='running'
            )
            db.add(log)
            db.commit()
            log_id = log.id
            
            self._emit_status(f"Starting execution for {channel.name}")
            
            try:
                # Run pipeline
                video = self.pipeline.create_video_for_channel(channel)
                
                # Update log
                log.status = 'success'
                log.completed_at = datetime.utcnow()
                log.details = {'video_id': video.id if video else None}
                db.commit()
                
                self._emit_status(f"✓ Completed: {channel.name}")
                logger.info(f"Successfully executed channel: {channel.name}")
                
                return video
            
            except Exception as e:
                # Update log with error
                log.status = 'failed'
                log.completed_at = datetime.utcnow()
                log.error_message = str(e)
                db.commit()
                
                # Update channel status
                channel.status = 'error'
                db.commit()
                
                self._emit_status(f"✗ Failed: {channel.name} - {str(e)}")
                logger.error(f"Failed to execute channel {channel.name}: {e}")
                
                return None
        
        finally:
            db.close()
    
    def execute_all_active_channels(self, job_type='daily_run'):
        """
        Execute content creation for all active channels
        Runs sequentially to avoid overwhelming system
        """
        db = get_db_session()
        try:
            channels = db.query(Channel).filter(Channel.status == 'active').all()
            logger.info(f"Executing {len(channels)} active channels")
            
            results = []
            for channel in channels:
                try:
                    result = self.execute_channel(channel.id, job_type)
                    results.append({
                        'channel_id': channel.id,
                        'channel_name': channel.name,
                        'success': result is not None
                    })
                    
                    # Wait between channels to avoid rate limits
                    time.sleep(5)
                
                except Exception as e:
                    logger.error(f"Error executing channel {channel.name}: {e}")
                    results.append({
                        'channel_id': channel.id,
                        'channel_name': channel.name,
                        'success': False,
                        'error': str(e)
                    })
            
            return results
        finally:
            db.close()
    
    def execute_channel_async(self, channel_id, job_type='manual'):
        """Execute channel in background thread"""
        thread = threading.Thread(
            target=self.execute_channel,
            args=(channel_id, job_type)
        )
        thread.daemon = True
        thread.start()
        return thread
    
    def _emit_status(self, message):
        """Emit status update via WebSocket"""
        if self.socketio:
            try:
                self.socketio.emit('execution_status', {'message': message})
            except:
                pass
        logger.info(message)
