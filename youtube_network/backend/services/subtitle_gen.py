import os
from datetime import timedelta
from backend.utils.logger import get_logger

logger = get_logger('subtitle_gen')

class SubtitleGenerator:
    def generate_srt(self, script, audio_duration, output_path):
        """
        Generate SRT subtitle file from script
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Split script into sentences
            sentences = self._split_into_sentences(script)
            
            # Calculate timing for each sentence
            time_per_sentence = audio_duration / len(sentences)
            
            # Generate SRT content
            srt_content = []
            for i, sentence in enumerate(sentences):
                start_time = i * time_per_sentence
                end_time = (i + 1) * time_per_sentence
                
                srt_content.append(f"{i + 1}")
                srt_content.append(f"{self._format_time(start_time)} --> {self._format_time(end_time)}")
                srt_content.append(sentence.strip())
                srt_content.append("")
            
            # Write to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(srt_content))
            
            logger.info(f"Subtitles generated: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Error generating subtitles: {e}")
            raise
    
    def _split_into_sentences(self, text):
        """Split text into sentences"""
        # Simple sentence splitting
        sentences = []
        for line in text.split('\n'):
            line = line.strip()
            if line:
                # Split by period, exclamation, question mark
                parts = line.replace('!', '.').replace('?', '.').split('.')
                for part in parts:
                    part = part.strip()
                    if part:
                        sentences.append(part)
        
        return sentences if sentences else [text]
    
    def _format_time(self, seconds):
        """Format seconds to SRT time format (HH:MM:SS,mmm)"""
        td = timedelta(seconds=seconds)
        hours = int(td.total_seconds() // 3600)
        minutes = int((td.total_seconds() % 3600) // 60)
        secs = int(td.total_seconds() % 60)
        millis = int((td.total_seconds() % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
