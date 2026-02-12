import sys
import os

def test_topic_generation():
    """Test topic generation"""
    print("\n1. Testing Topic Generation...")
    from backend.services.topic_generator import TopicGenerator
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    topic_gen = TopicGenerator(
        ollama_url=config['llm']['base_url'],
        model=config['llm']['model']
    )
    
    topic = topic_gen.generate_topic("Lions")
    print(f"✓ Generated topic: {topic}")
    return topic

def test_script_generation(topic):
    """Test script generation"""
    print("\n2. Testing Script Generation...")
    from backend.services.topic_generator import TopicGenerator
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    topic_gen = TopicGenerator(
        ollama_url=config['llm']['base_url'],
        model=config['llm']['model']
    )
    
    script = topic_gen.generate_script(topic, "Lions", duration_seconds=75)
    print(f"✓ Generated script: {len(script)} characters")
    print(f"Preview: {script[:200]}...")
    return script

def test_tts(script):
    """Test text-to-speech"""
    print("\n3. Testing Text-to-Speech...")
    from backend.services.tts_service import TTSService
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    tts = TTSService(
        voice=config['tts']['voice'],
        rate=config['tts']['rate'],
        volume=config['tts']['volume']
    )
    
    os.makedirs('data/audio', exist_ok=True)
    audio_path = 'data/audio/test.mp3'
    
    tts.generate_audio(script, audio_path)
    print(f"✓ Audio generated: {audio_path}")
    
    duration = tts.get_audio_duration(audio_path)
    print(f"✓ Audio duration: {duration:.2f} seconds")
    return audio_path, duration

def test_video_creation(audio_path):
    """Test video creation"""
    print("\n4. Testing Video Creation...")
    from backend.services.video_builder import VideoBuilder
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    video_builder = VideoBuilder(
        pexels_api_key=config.get('pexels_api_key', ''),
        footage_cache_dir='assets/footage'
    )
    
    os.makedirs('data/videos', exist_ok=True)
    video_path = 'data/videos/test.mp4'
    
    video_builder.create_video(
        audio_path,
        "Lions",
        video_path,
        resolution=config['content']['resolution'],
        fps=config['content']['fps']
    )
    print(f"✓ Video created: {video_path}")
    return video_path

def test_subtitles(script, duration):
    """Test subtitle generation"""
    print("\n5. Testing Subtitle Generation...")
    from backend.services.subtitle_gen import SubtitleGenerator
    
    subtitle_gen = SubtitleGenerator()
    
    os.makedirs('data/videos', exist_ok=True)
    subtitle_path = 'data/videos/test.srt'
    
    subtitle_gen.generate_srt(script, duration, subtitle_path)
    print(f"✓ Subtitles generated: {subtitle_path}")
    return subtitle_path

def test_thumbnail(topic):
    """Test thumbnail generation"""
    print("\n6. Testing Thumbnail Generation...")
    from backend.services.thumbnail_gen import ThumbnailGenerator
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    thumbnail_gen = ThumbnailGenerator(
        width=config['thumbnail']['width'],
        height=config['thumbnail']['height'],
        font_size=config['thumbnail']['font_size']
    )
    
    os.makedirs('data/thumbnails', exist_ok=True)
    thumbnail_path = 'data/thumbnails/test.jpg'
    
    thumbnail_gen.generate_thumbnail(topic, thumbnail_path)
    print(f"✓ Thumbnail generated: {thumbnail_path}")
    return thumbnail_path

def test_deduplication():
    """Test semantic deduplication"""
    print("\n7. Testing Semantic Deduplication...")
    from backend.services.deduplicator import SemanticDeduplicator
    from backend.utils.config_loader import load_config
    
    config = load_config('config.yaml')
    deduplicator = SemanticDeduplicator(
        model_name=config['deduplication']['model'],
        threshold=config['deduplication']['similarity_threshold']
    )
    
    # Test similar topics
    topic1 = "The Hunting Strategies of Lions"
    topic2 = "How Lions Hunt Their Prey"
    topic3 = "The Evolution of Birds"
    
    emb1 = deduplicator.generate_embedding(topic1)
    emb2 = deduplicator.generate_embedding(topic2)
    
    is_dup, similarity = deduplicator.is_duplicate(topic2, [emb1])
    print(f"✓ Topic 1: {topic1}")
    print(f"✓ Topic 2: {topic2}")
    print(f"✓ Similarity: {similarity:.2f} (Duplicate: {is_dup})")
    
    is_dup, similarity = deduplicator.is_duplicate(topic3, [emb1])
    print(f"✓ Topic 3: {topic3}")
    print(f"✓ Similarity: {similarity:.2f} (Duplicate: {is_dup})")
    
    return True

def main():
    print("=" * 60)
    print("YouTube Network Manager - Pipeline Test")
    print("=" * 60)
    
    try:
        # Test each component
        topic = test_topic_generation()
        script = test_script_generation(topic)
        audio_path, duration = test_tts(script)
        video_path = test_video_creation(audio_path)
        subtitle_path = test_subtitles(script, duration)
        thumbnail_path = test_thumbnail(topic)
        test_deduplication()
        
        print("\n" + "=" * 60)
        print("✓ ALL TESTS PASSED")
        print("=" * 60)
        print("\nGenerated files:")
        print(f"  • Video: {video_path}")
        print(f"  • Audio: {audio_path}")
        print(f"  • Subtitles: {subtitle_path}")
        print(f"  • Thumbnail: {thumbnail_path}")
        print("\nThe pipeline is working correctly!")
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("✗ TEST FAILED")
        print("=" * 60)
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
