from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import random
from backend.utils.logger import get_logger

logger = get_logger('thumbnail_gen')

class ThumbnailGenerator:
    def __init__(self, width=1280, height=720, font_size=80):
        self.width = width
        self.height = height
        self.font_size = font_size
    
    def generate_thumbnail(self, topic, output_path):
        """
        Generate thumbnail for video
        """
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Create base image with gradient background
            img = self._create_gradient_background()
            
            # Add text
            img = self._add_text(img, topic)
            
            # Save thumbnail
            img.save(output_path, 'JPEG', quality=95)
            
            logger.info(f"Thumbnail generated: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"Error generating thumbnail: {e}")
            # Create simple fallback
            return self._create_fallback_thumbnail(topic, output_path)
    
    def _create_gradient_background(self):
        """Create gradient background"""
        img = Image.new('RGB', (self.width, self.height))
        draw = ImageDraw.Draw(img)
        
        # Random gradient colors
        colors = [
            ((20, 30, 48), (36, 59, 85)),      # Dark blue
            ((26, 32, 44), (49, 151, 149)),    # Teal
            ((17, 24, 39), (75, 85, 99)),      # Gray
            ((31, 41, 55), (107, 114, 128)),   # Slate
        ]
        
        color1, color2 = random.choice(colors)
        
        for y in range(self.height):
            r = int(color1[0] + (color2[0] - color1[0]) * y / self.height)
            g = int(color1[1] + (color2[1] - color1[1]) * y / self.height)
            b = int(color1[2] + (color2[2] - color1[2]) * y / self.height)
            draw.rectangle([(0, y), (self.width, y+1)], fill=(r, g, b))
        
        return img
    
    def _add_text(self, img, text):
        """Add text overlay to image"""
        draw = ImageDraw.Draw(img)
        
        # Try to load font
        try:
            font = ImageFont.truetype("arial.ttf", self.font_size)
        except:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", self.font_size)
            except:
                font = ImageFont.load_default()
        
        # Wrap text
        wrapped_text = self._wrap_text(text, font, self.width - 100)
        
        # Calculate text position (centered)
        bbox = draw.multiline_textbbox((0, 0), wrapped_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        x = (self.width - text_width) // 2
        y = (self.height - text_height) // 2
        
        # Draw text shadow
        shadow_offset = 4
        draw.multiline_text(
            (x + shadow_offset, y + shadow_offset),
            wrapped_text,
            font=font,
            fill=(0, 0, 0),
            align='center'
        )
        
        # Draw main text
        draw.multiline_text(
            (x, y),
            wrapped_text,
            font=font,
            fill=(255, 255, 255),
            align='center'
        )
        
        return img
    
    def _wrap_text(self, text, font, max_width):
        """Wrap text to fit within max width"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            # For default font, approximate width
            if hasattr(font, 'getbbox'):
                bbox = font.getbbox(test_line)
                width = bbox[2] - bbox[0]
            else:
                width = len(test_line) * 10
            
            if width <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return '\n'.join(lines)
    
    def _create_fallback_thumbnail(self, topic, output_path):
        """Create simple fallback thumbnail"""
        try:
            img = Image.new('RGB', (self.width, self.height), color=(30, 40, 60))
            draw = ImageDraw.Draw(img)
            
            # Simple text
            font = ImageFont.load_default()
            text = topic[:50] + '...' if len(topic) > 50 else topic
            
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (self.width - text_width) // 2
            y = (self.height - text_height) // 2
            
            draw.text((x, y), text, font=font, fill=(255, 255, 255))
            
            img.save(output_path, 'JPEG', quality=95)
            return output_path
        except Exception as e:
            logger.error(f"Error creating fallback thumbnail: {e}")
            raise
