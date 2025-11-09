"""
Embeddings generation and caching for semantic search.
"""

import hashlib
import logging
from typing import List, Optional
from .llm_client import LMStudioClient

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """
    Generates and caches text embeddings for semantic search.
    """
    
    def __init__(self):
        self.llm_client = LMStudioClient()
        self.cache = {}  # In-memory cache
        self.embedding_dimension = 384  # Default for nomic-embed
    
    def generate(self, text: str, use_cache: bool = True) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
            use_cache: Whether to use cached embeddings
        
        Returns:
            Embedding vector as list of floats
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        # Generate cache key
        text_hash = self._hash_text(text)
        
        # Check cache
        if use_cache and text_hash in self.cache:
            logger.debug(f"Using cached embedding for text hash: {text_hash[:8]}")
            return self.cache[text_hash]
        
        try:
            # Generate embedding
            embedding = self.llm_client.get_embeddings(text)
            
            # Cache the result
            if use_cache:
                self.cache[text_hash] = embedding
            
            return embedding
        
        except Exception as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            # Return zero vector as fallback
            return [0.0] * self.embedding_dimension
    
    def generate_batch(
        self,
        texts: List[str],
        use_cache: bool = True
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            use_cache: Whether to use cached embeddings
        
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        embeddings = []
        uncached_texts = []
        uncached_indices = []
        
        # Check cache for each text
        for i, text in enumerate(texts):
            text_hash = self._hash_text(text)
            
            if use_cache and text_hash in self.cache:
                embeddings.append(self.cache[text_hash])
            else:
                embeddings.append(None)  # Placeholder
                uncached_texts.append(text)
                uncached_indices.append(i)
        
        # Generate embeddings for uncached texts
        if uncached_texts:
            try:
                new_embeddings = self.llm_client.get_embeddings(uncached_texts)
                
                # Fill in the embeddings
                for idx, embedding in zip(uncached_indices, new_embeddings):
                    embeddings[idx] = embedding
                    
                    # Cache new embeddings
                    if use_cache:
                        text_hash = self._hash_text(texts[idx])
                        self.cache[text_hash] = embedding
            
            except Exception as e:
                logger.error(f"Failed to generate batch embeddings: {str(e)}")
                # Fill remaining with zero vectors
                for idx in uncached_indices:
                    embeddings[idx] = [0.0] * self.embedding_dimension
        
        return embeddings
    
    def _hash_text(self, text: str) -> str:
        """Generate hash for text caching."""
        return hashlib.sha256(text.encode()).hexdigest()
    
    def clear_cache(self):
        """Clear embedding cache."""
        self.cache.clear()
        logger.info("Embedding cache cleared")
    
    def get_cache_size(self) -> int:
        """Get number of cached embeddings."""
        return len(self.cache)
