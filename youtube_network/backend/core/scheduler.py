from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from backend.core.executor import ChannelExecutor
from backend.utils.logger import get_logger
from datetime import datetime

logger = get_logger('scheduler')

scheduler_instance = None

def init_scheduler(config, socketio=None):
    """Initialize the scheduler for daily automated runs"""
    global scheduler_instance
    
    if not config['scheduler']['enabled']:
        logger.info("Scheduler disabled in config")
        return None
    
    scheduler_instance = BackgroundScheduler()
    executor = ChannelExecutor(config, socketio)
    
    # Parse daily run time
    run_time = config['scheduler']['daily_run_time']
    hour, minute = map(int, run_time.split(':'))
    
    # Schedule daily execution
    scheduler_instance.add_job(
        func=lambda: daily_execution_job(executor),
        trigger=CronTrigger(hour=hour, minute=minute),
        id='daily_channel_execution',
        name='Daily Channel Execution',
        replace_existing=True
    )
    
    scheduler_instance.start()
    logger.info(f"✓ Scheduler started - Daily execution at {run_time}")
    
    return scheduler_instance

def daily_execution_job(executor):
    """Job function for daily execution"""
    logger.info("=" * 60)
    logger.info(f"DAILY EXECUTION STARTED: {datetime.now()}")
    logger.info("=" * 60)
    
    try:
        results = executor.execute_all_active_channels(job_type='daily_run')
        
        success_count = sum(1 for r in results if r.get('success'))
        total_count = len(results)
        
        logger.info("=" * 60)
        logger.info(f"DAILY EXECUTION COMPLETED: {success_count}/{total_count} succeeded")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Daily execution failed: {e}")

def get_scheduler():
    """Get scheduler instance"""
    return scheduler_instance
