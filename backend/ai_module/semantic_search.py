"""
Semantic search engine for conversations.
Uses embeddings and cosine similarity for intelligent search.
"""

import logging
from typing import List, Dict, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from .embeddings import EmbeddingGenerator

logger = logging.getLogger(__name__)


class SemanticSearchEngine:
    """
    Performs semantic search across conversations using embeddings.
    """
    
    def __init__(self, similarity_threshold: float = 0.3):
        """
        Initialize semantic search engine.
        
        Args:
            similarity_threshold: Minimum similarity score for results
        """
        self.embedding_gen = EmbeddingGenerator()
        self.similarity_threshold = similarity_threshold
    
    def search_conversations(
        self,
        query: str,
        conversations: List[Dict],
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Search conversations semantically.
        
        Args:
            query: Search query
            conversations: List of conversation dicts with 'id', 'title', 'summary', 'messages'
            top_k: Number of top results to return
        
        Returns:
            List of (conversation_id, similarity_score) tuples
        """
        if not query or not conversations:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_gen.generate(query)
            query_embedding = np.array(query_embedding).reshape(1, -1)
            
            results = []
            
            for conv in conversations:
                conv_id = conv.get('id', '')
                title = conv.get('title', '')
                summary = conv.get('summary', '')
                messages = conv.get('messages', [])
                
                # Combine searchable text
                searchable_text = []
                
                if title:
                    searchable_text.append(title)
                
                if summary:
                    searchable_text.append(summary)
                
                # Add message content
                if isinstance(messages, list):
                    for msg in messages:
                        if isinstance(msg, str):
                            searchable_text.append(msg)
                        elif isinstance(msg, dict):
                            content = msg.get('content', '')
                            if content:
                                searchable_text.append(content)
                
                if not searchable_text:
                    continue
                
                # Generate embeddings for conversation content
                conv_embeddings = self.embedding_gen.generate_batch(searchable_text)
                conv_embeddings = np.array(conv_embeddings)
                
                # Calculate similarities
                similarities = cosine_similarity(query_embedding, conv_embeddings)[0]
                
                # Use maximum similarity
                max_similarity = float(np.max(similarities))
                
                if max_similarity >= self.similarity_threshold:
                    results.append((conv_id, max_similarity))
            
            # Sort by similarity (descending)
            results.sort(key=lambda x: x[1], reverse=True)
            
            logger.info(f"Found {len(results)} conversations matching query")
            
            return results[:top_k]
        
        except Exception as e:
            logger.error(f"Semantic search failed: {str(e)}")
            return []
    
    def find_similar_messages(
        self,
        message_text: str,
        all_messages: List[Dict],
        top_k: int = 3,
        exclude_conversation_id: str = None
    ) -> List[Tuple[str, float]]:
        """
        Find messages similar to a given message.
        
        Args:
            message_text: Text to find similar messages for
            all_messages: List of message dicts with 'id', 'content', 'conversation_id'
            top_k: Number of results
            exclude_conversation_id: Exclude messages from this conversation
        
        Returns:
            List of (message_id, similarity_score) tuples
        """
        if not message_text or not all_messages:
            return []
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_gen.generate(message_text)
            query_embedding = np.array(query_embedding).reshape(1, -1)
            
            results = []
            
            for msg in all_messages:
                msg_id = msg.get('id', '')
                content = msg.get('content', '')
                conv_id = msg.get('conversation_id', '')
                
                # Skip if from excluded conversation
                if exclude_conversation_id and conv_id == exclude_conversation_id:
                    continue
                
                if not content:
                    continue
                
                # Generate embedding
                msg_embedding = self.embedding_gen.generate(content)
                msg_embedding = np.array(msg_embedding).reshape(1, -1)
                
                # Calculate similarity
                similarity = cosine_similarity(query_embedding, msg_embedding)[0][0]
                
                if similarity >= self.similarity_threshold:
                    results.append((msg_id, float(similarity)))
            
            # Sort by similarity
            results.sort(key=lambda x: x[1], reverse=True)
            
            return results[:top_k]
        
        except Exception as e:
            logger.error(f"Similar message search failed: {str(e)}")
            return []
    
    def cluster_conversations(
        self,
        conversations: List[Dict],
        num_clusters: int = 5
    ) -> Dict[int, List[str]]:
        """
        Cluster conversations by semantic similarity.
        
        Args:
            conversations: List of conversation dicts
            num_clusters: Number of clusters
        
        Returns:
            Dict mapping cluster_id to list of conversation_ids
        """
        if not conversations or len(conversations) < num_clusters:
            return {0: [conv['id'] for conv in conversations]}
        
        try:
            from sklearn.cluster import KMeans
            
            # Generate embeddings for all conversations
            conv_texts = []
            conv_ids = []
            
            for conv in conversations:
                text = f"{conv.get('title', '')} {conv.get('summary', '')}"
                if text.strip():
                    conv_texts.append(text)
                    conv_ids.append(conv['id'])
            
            if not conv_texts:
                return {}
            
            embeddings = self.embedding_gen.generate_batch(conv_texts)
            embeddings = np.array(embeddings)
            
            # Perform clustering
            kmeans = KMeans(n_clusters=min(num_clusters, len(conv_texts)), random_state=42)
            labels = kmeans.fit_predict(embeddings)
            
            # Group by cluster
            clusters = {}
            for conv_id, label in zip(conv_ids, labels):
                label = int(label)
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append(conv_id)
            
            logger.info(f"Clustered {len(conv_texts)} conversations into {len(clusters)} groups")
            
            return clusters
        
        except Exception as e:
            logger.error(f"Clustering failed: {str(e)}")
            return {0: [conv['id'] for conv in conversations]}
