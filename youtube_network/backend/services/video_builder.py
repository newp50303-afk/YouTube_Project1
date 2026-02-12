import ffmpeg
import requests
import os
import random
from pathlib import Path
from backend.utils.logger import get_logger

logger = get_logger('video_builder')

class VideoBuilder:
    def __init__(self, pexels_api_key='', footage_cache_dir='assets/footage'):
        self.pexels_api_key = pexels_api_key
        self.footage_cache_dir = footage_cache_dir
        os.makedirs(footage_cache_dir, exist_ok=True)
    
    def search_footage(self, niche, num_clips=5):
        """Search for stock footage on Pexels"""
        if not self.pexels_api_key:
            logger.warning("No Pexels API key, will use fallback video")
            return []
        
        clips = []
        try:
            headers = {'Authorization': self.pexels_api_key}
            response = requests.get(
                f'https://api.pexels.com/videos/search',
                headers=headers,
                params={
                    'query': niche,
                    'per_page': num_clips * 2,
                    'orientation': 'landscape'
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                for video in data.get('videos', [])[:num_clips]:
                    video_files = video.get('video_files', [])
                    hd_file = next((f for f in video_files if f.get('quality') == 'hd'), None)
                    if not hd_file:
                        hd_file = video_files[0] if video_files else None
                    if hd_file:
                        clips.append(hd_file['link'])
            
            logger.info(f"Found {len(clips)} clips for {niche}")
            return clips
        
        except Exception as e:
            logger.error(f"Error searching footage: {e}")
            return []
    
    def download_clip(self, url, output_path):
        """Download video clip from URL"""
        try:
            response = requests.get(url, stream=True, timeout=60)
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return output_path
        except Exception as e:
            logger.error(f"Error downloading clip: {e}")
            return None
    
    def create_video(self, audio_path, niche, output_path, resolution='1920x1080', fps=30):
        """
        Create video from audio + stock footage
        """
        try:
            audio_duration = self._get_audio_duration(audio_path)
            logger.info(f"Creating video for {niche}, duration: {audio_duration}s")
            
            clip_urls = self.search_footage(niche, num_clips=5)
            
            if not clip_urls:
                logger.info("No footage found, using fallback video")
                return self._create_fallback_video(audio_path, output_path, audio_duration, resolution, fps)
            
            temp_clips = []
            for i, url in enumerate(clip_urls):
                clip_path = os.path.join(self.footage_cache_dir, f'temp_clip_{i}.mp4')
                if self.download_clip(url, clip_path):
                    temp_clips.append(clip_path)
            
            if not temp_clips:
                return self._create_fallback_video(audio_path, output_path, audio_duration, resolution, fps)
            
            concat_path = os.path.join(self.footage_cache_dir, 'concat.mp4')
            self._concatenate_clips(temp_clips, concat_path, audio_duration)
            
            self._add_audio(concat_path, audio_path, output_path)
            
            for clip in temp_clips:
                try:
                    os.remove(clip)
                except:
                    pass
            
            logger.info(f"Video created: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Error creating video: {e}")
            return self._create_fallback_video(audio_path, output_path, audio_duration, resolution, fps)
    
    def _concatenate_clips(self, clips, output_path, target_duration):
        """Concatenate video clips to match audio duration"""
        try:
            # Simple concat for now
            inputs = [ffmpeg.input(clip) for clip in clips]
            concat = ffmpeg.concat(*inputs, v=1, a=0).node
            
            (
                ffmpeg
                .output(concat[0], output_path, t=target_duration, vcodec='libx264', pix_fmt='yuv420p')
                .overwrite_output()
                .run(quiet=True, capture_stderr=True)
            )
            
            return output_path
        except Exception as e:
            logger.error(f"Error concatenating clips: {e}")
            raise
    
    def _add_audio(self, video_path, audio_path, output_path):
        """Add audio track to video"""
        try:
            video = ffmpeg.input(video_path)
            audio = ffmpeg.input(audio_path)
            
            (
                ffmpeg
                .output(video, audio, output_path, vcodec='copy', acodec='aac', shortest=None)
                .overwrite_output()
                .run(quiet=True, capture_stderr=True)
            )
            
            return output_path
        except Exception as e:
            logger.error(f"Error adding audio: {e}")
            raise
    
    def _create_fallback_video(self, audio_path, output_path, duration, resolution, fps):
        """Create simple video with solid background"""
        try:
            width, height = resolution.split('x')
            
            (
                ffmpeg
                .input(f'color=c=black:s={resolution}:d={duration}:r={fps}', f='lavfi')
                .input(audio_path)
                .output(output_path, vcodec='libx264', acodec='aac', pix_fmt='yuv420p', shortest=None)
                .overwrite_output()
                .run(quiet=True, capture_stderr=True)
            )
            
            logger.info(f"Fallback video created: {output_path}")
            return output_path
        except Exception as e:
            logger.error(f"Error creating fallback video: {e}")
            raise
    
    def _get_audio_duration(self, audio_path):
        """Get audio duration using FFprobe"""
        try:
            probe = ffmpeg.probe(audio_path)
            duration = float(probe['streams'][0]['duration'])
            return duration
        except:
            return 75
