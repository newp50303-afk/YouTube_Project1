import requests
import random
from backend.utils.logger import get_logger

logger = get_logger('topic_generator')

class TopicGenerator:
    def __init__(self, ollama_url='http://localhost:11434', model='llama3.2:3b'):
        self.ollama_url = ollama_url
        self.model = model
    
    def generate_topic(self, niche, historical_topics=None):
        """
        Generate a unique documentary topic for a channel niche
        """
        history_context = ""
        if historical_topics:
            recent = historical_topics[-10:]
            history_context = f"\n\nPrevious topics to avoid:\n" + "\n".join([f"- {t}" for t in recent])
        
        prompt = f"""Generate ONE unique, specific documentary topic about {niche}.

Requirements:
- Must be about {niche}
- Specific and focused (not generic)
- Suitable for 60-90 second nature documentary
- Educational and engaging
- Different from previous topics{history_context}

Return ONLY the topic title, nothing else.

Topic:"""
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.9,
                        "top_p": 0.95
                    }
                },
                timeout=30
            )
            
            if response.status_code == 200:
                topic = response.json()['response'].strip()
                topic = topic.replace('"', '').replace('\n', ' ').strip()
                logger.info(f"Generated topic: {topic}")
                return topic
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        
        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, using fallback")
            return self._fallback_topic(niche)
    
    def _fallback_topic(self, niche):
        """Fallback topic generation if LLM fails"""
        templates = [
            f"The Secret Life of {niche}",
            f"How {niche} Survive in the Wild",
            f"The Hunting Strategies of {niche}",
            f"Discovering {niche} Habitats",
            f"The Evolution of {niche}",
            f"{niche}: Nature's Perfect Hunter",
            f"The Social Behavior of {niche}",
            f"Protecting {niche} in the Modern World",
            f"The Amazing Adaptations of {niche}",
            f"{niche} and Their Ecosystem"
        ]
        return random.choice(templates)
    
    def generate_script(self, topic, niche, duration_seconds=75):
        """Generate documentary script"""
        
        word_count = int(duration_seconds * 2.5)
        
        prompt = f"""Write a {duration_seconds}-second nature documentary script about: {topic}

Requirements:
- Approximately {word_count} words
- Focus on {niche}
- Documentary style (David Attenborough tone)
- Educational and captivating
- Natural flow for voiceover
- No scene descriptions, only narration text

Script:"""
        
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                script = response.json()['response'].strip()
                logger.info(f"Generated script: {len(script)} characters")
                return script
            else:
                raise Exception(f"Ollama API error: {response.status_code}")
        
        except Exception as e:
            logger.warning(f"Script generation failed: {e}, using fallback")
            return self._fallback_script(topic, niche, word_count)
    
    def _fallback_script(self, topic, niche, word_count):
        """Fallback script if LLM fails"""
        return f"""In the vast wilderness, {niche} represent one of nature's most fascinating creatures. 
        
{topic} reveals the incredible adaptations these animals have developed over millions of years. 
Their survival depends on complex behaviors that scientists are only beginning to understand. 

From their hunting techniques to their social structures, every aspect tells a story of evolution and adaptation. 
These magnificent creatures have mastered their environment through thousands of generations of natural selection.

In this documentary, we explore the hidden world of {niche} and discover what makes them truly remarkable. 
Their story is one of resilience, intelligence, and the endless wonder of the natural world."""
