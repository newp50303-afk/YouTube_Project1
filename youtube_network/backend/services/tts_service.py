import edge_tts
import asyncio
import os
from backend.utils.logger import get_logger

logger = get_logger('tts')

class TTSService:
    def __init__(self, voice='en-US-GuyNeural', rate='+0%', volume='+0%'):
        self.voice = voice
        self.rate = rate
        self.volume = volume
    
    async def _generate_async(self, text, output_path):
        """Async TTS generation"""
        communicate = edge_tts.Communicate(
            text,
            self.voice,
            rate=self.rate,
            volume=self.volume
        )
        await communicate.save(output_path)
    
    def generate_audio(self, text, output_path):
        """
        Generate speech audio from text
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            asyncio.run(self._generate_async(text, output_path))
            
            if os.path.exists(output_path):
                logger.info(f"Audio generated: {output_path}")
                return output_path
            else:
                raise Exception("Audio file not created")
        
        except Exception as e:
            logger.error(f"Error generating audio: {e}")
            raise
    
    def get_audio_duration(self, audio_path):
        """Get duration of audio file in seconds"""
        try:
            import ffmpeg
            probe = ffmpeg.probe(audio_path)
            duration = float(probe['streams'][0]['duration'])
            return duration
        except:
            return 75
