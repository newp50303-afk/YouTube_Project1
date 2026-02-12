from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, JSON, ForeignKey, LargeBinary
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

Base = declarative_base()

class Channel(Base):
    __tablename__ = 'channels'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False, unique=True)
    niche = Column(String, nullable=False)
    youtube_channel_id = Column(String)
    status = Column(String, default='active')
    daily_quota = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_run = Column(DateTime)
    total_videos = Column(Integer, default=0)
    config = Column(JSON)
    
    videos = relationship("VideoHistory", back_populates="channel", cascade="all, delete-orphan")
    logs = relationship("ExecutionLog", back_populates="channel", cascade="all, delete-orphan")
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'niche': self.niche,
            'youtube_channel_id': self.youtube_channel_id,
            'status': self.status,
            'daily_quota': self.daily_quota,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'total_videos': self.total_videos,
            'config': self.config or {}
        }

class VideoHistory(Base):
    __tablename__ = 'video_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_id = Column(Integer, ForeignKey('channels.id'), nullable=False)
    topic = Column(Text, nullable=False)
    script = Column(Text)
    video_path = Column(String)
    youtube_id = Column(String)
    published_at = Column(DateTime, default=datetime.utcnow)
    embedding = Column(LargeBinary)
    metadata = Column(JSON)
    
    channel = relationship("Channel", back_populates="videos")
    
    def to_dict(self):
        return {
            'id': self.id,
            'channel_id': self.channel_id,
            'topic': self.topic,
            'youtube_id': self.youtube_id,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'metadata': self.metadata or {}
        }

class ExecutionLog(Base):
    __tablename__ = 'execution_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    channel_id = Column(Integer, ForeignKey('channels.id'))
    job_type = Column(String)
    status = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    details = Column(JSON)
    
    channel = relationship("Channel", back_populates="logs")
    
    def to_dict(self):
        return {
            'id': self.id,
            'channel_id': self.channel_id,
            'job_type': self.job_type,
            'status': self.status,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error_message': self.error_message,
            'details': self.details or {}
        }

class SystemConfig(Base):
    __tablename__ = 'system_config'
    
    key = Column(String, primary_key=True)
    value = Column(Text)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Database connection
engine = None
SessionLocal = None

def init_db(db_path='data/database.db'):
    global engine, SessionLocal
    
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    engine = create_engine(f'sqlite:///{db_path}', echo=False)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    Base.metadata.create_all(bind=engine)
    print(f"✓ Database initialized: {db_path}")
    return engine

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session():
    return SessionLocal()
