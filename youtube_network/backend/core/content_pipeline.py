import os
from datetime import datetime
from backend.services.topic_generator import TopicGenerator
from backend.services.deduplicator import SemanticDeduplicator
from backend.services.tts_service import TTSService
from backend.services.video_builder import VideoBuilder
from backend.services.subtitle_gen import SubtitleGenerator
from backend.services.thumbnail_gen import ThumbnailGenerator
from backend.services.youtube_uploader import YouTubeUploader
from backend.models.database import get_db_session, VideoHistory
from backend.utils.logger import get_logger
import random

logger = get_logger('content_pipeline')

class ContentPipeline:
    def __init__(self, config):
        self.config = config
        
        # Initialize services
        self.topic_gen = TopicGenerator(
            ollama_url=config['llm']['base_url'],
            model=config['llm']['model']
        )
        
        self.deduplicator = SemanticDeduplicator(
            model_name=config['deduplication']['model'],
            threshold=config['deduplication']['similarity_threshold']
        )
        
        self.tts = TTSService(
            voice=config['tts']['voice'],
            rate=config['tts']['rate'],
            volume=config['tts']['volume']
        )
        
        self.video_builder = VideoBuilder(
            pexels_api_key=config.get('pexels_api_key', ''),
            footage_cache_dir='assets/footage'
        )
        
        self.subtitle_gen = SubtitleGenerator()
        self.thumbnail_gen = ThumbnailGenerator(
            width=config['thumbnail']['width'],
            height=config['thumbnail']['height'],
            font_size=config['thumbnail']['font_size']
        )
        
        self.youtube_uploader = YouTubeUploader()
    
    def create_video_for_channel(self, channel):
        """
        Complete pipeline to create one video for a channel
        Returns: VideoHistory object or None if failed
        """
        try:
            logger.info(f"Starting content creation for channel: {channel.name}")
            
            # Step 1: Get historical topics and embeddings
            historical_topics, historical_embeddings = self._get_channel_history(channel)
            
            # Step 2: Generate unique topic
            logger.info("Generating unique topic...")
            
            def generate_topic_func():
                return self.topic_gen.generate_topic(channel.niche, historical_topics)
            
            topic, embedding = self.deduplicator.find_unique_topic(
                generate_topic_func,
                historical_embeddings,
                max_attempts=10
            )
            
            if not topic:
                raise Exception("Could not generate unique topic after 10 attempts")
            
            logger.info(f"✓ Topic: {topic}")
            
            # Step 3: Generate script
            logger.info("Generating script...")
            duration = random.randint(
                self.config['content']['video_duration_seconds'][0],
                self.config['content']['video_duration_seconds'][1]
            )
            script = self.topic_gen.generate_script(topic, channel.niche, duration)
            logger.info(f"✓ Script generated: {len(script)} characters")
            
            # Step 4: Generate audio
            logger.info("Generating audio...")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            audio_path = f"data/audio/{channel.name}_{timestamp}.mp3"
            os.makedirs(os.path.dirname(audio_path), exist_ok=True)
            self.tts.generate_audio(script, audio_path)
            logger.info(f"✓ Audio generated")
            
            # Step 5: Create video
            logger.info("Creating video...")
            video_path = f"data/videos/{channel.name}/{timestamp}.mp4"
            os.makedirs(os.path.dirname(video_path), exist_ok=True)
            self.video_builder.create_video(
                audio_path,
                channel.niche,
                video_path,
                resolution=self.config['content']['resolution'],
                fps=self.config['content']['fps']
            )
            logger.info(f"✓ Video created")
            
            # Step 6: Generate subtitles
            logger.info("Generating subtitles...")
            subtitle_path = video_path.replace('.mp4', '.srt')
            audio_duration = self.tts.get_audio_duration(audio_path)
            self.subtitle_gen.generate_srt(script, audio_duration, subtitle_path)
            logger.info(f"✓ Subtitles generated")
            
            # Step 7: Generate thumbnail
            logger.info("Generating thumbnail...")
            thumbnail_path = f"data/thumbnails/{channel.name}_{timestamp}.jpg"
            os.makedirs(os.path.dirname(thumbnail_path), exist_ok=True)
            self.thumbnail_gen.generate_thumbnail(topic, thumbnail_path)
            logger.info(f"✓ Thumbnail generated")
            
            # Step 8: Upload to YouTube (optional)
            youtube_id = None
            if self.config.get('youtube_enabled', False):
                logger.info("Uploading to YouTube...")
                youtube_id = self.youtube_uploader.upload_video(
                    video_path,
                    title=topic,
                    description=script,
                    category_id=self.config['youtube']['category_id'],
                    privacy=self.config['youtube']['privacy_status']
                )
            
            # Step 9: Save to database
            logger.info("Saving to database...")
            db = get_db_session()
            try:
                video_history = VideoHistory(
                    channel_id=channel.id,
                    topic=topic,
                    script=script,
                    video_path=video_path,
                    youtube_id=youtube_id,
                    embedding=self.deduplicator.serialize_embedding(embedding),
                    metadata={
                        'audio_path': audio_path,
                        'subtitle_path': subtitle_path,
                        'thumbnail_path': thumbnail_path,
                        'duration': audio_duration
                    }
                )
                db.add(video_history)
                
                # Update channel stats
                channel.total_videos += 1
                channel.last_run = datetime.utcnow()
                
                db.commit()
                logger.info(f"✓ Video saved to database")
                
                return video_history
            finally:
                db.close()
        
        except Exception as e:
            logger.error(f"Error in content pipeline: {e}")
            raise
    
    def _get_channel_history(self, channel):
        """Get historical topics and embeddings for deduplication"""
        db = get_db_session()
        try:
            lookback = self.config['deduplication']['lookback_videos']
            videos = db.query(VideoHistory).filter(
                VideoHistory.channel_id == channel.id
            ).order_by(VideoHistory.published_at.desc()).limit(lookback).all()
            
            topics = [v.topic for v in videos]
            embeddings = []
            for v in videos:
                if v.embedding:
                    try:
                        emb = self.deduplicator.deserialize_embedding(v.embedding)
                        embeddings.append(emb)
                    except:
                        pass
            
            return topics, embeddings
        finally:
            db.close()
