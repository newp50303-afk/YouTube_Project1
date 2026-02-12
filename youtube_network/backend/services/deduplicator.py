from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import pickle

class SemanticDeduplicator:
    def __init__(self, model_name='all-MiniLM-L6-v2', threshold=0.85):
        self.model = SentenceTransformer(model_name)
        self.threshold = threshold
    
    def generate_embedding(self, text):
        """Generate embedding vector for text"""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def serialize_embedding(self, embedding):
        """Serialize embedding for database storage"""
        return pickle.dumps(embedding)
    
    def deserialize_embedding(self, serialized):
        """Deserialize embedding from database"""
        return pickle.loads(serialized)
    
    def is_duplicate(self, new_topic, historical_embeddings):
        """
        Check if new topic is duplicate of any historical topic
        Returns: (is_duplicate: bool, max_similarity: float)
        """
        if not historical_embeddings:
            return False, 0.0
        
        new_embedding = self.generate_embedding(new_topic)
        
        similarities = []
        for hist_embedding in historical_embeddings:
            similarity = cosine_similarity(
                new_embedding.reshape(1, -1),
                hist_embedding.reshape(1, -1)
            )[0][0]
            similarities.append(similarity)
        
        max_similarity = max(similarities)
        is_dup = max_similarity >= self.threshold
        
        return is_dup, max_similarity
    
    def find_unique_topic(self, generate_func, historical_embeddings, max_attempts=10):
        """
        Generate unique topics until one passes deduplication
        Returns: (topic: str, embedding: ndarray) or (None, None) if failed
        """
        for attempt in range(max_attempts):
            topic = generate_func()
            is_dup, similarity = self.is_duplicate(topic, historical_embeddings)
            
            if not is_dup:
                embedding = self.generate_embedding(topic)
                return topic, embedding
            
            print(f"  ⚠ Topic duplicate detected (similarity: {similarity:.2f}), retrying...")
        
        return None, None
