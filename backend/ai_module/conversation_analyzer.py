"""
Conversation analysis using AI.
Generates summaries, extracts topics, and analyzes sentiment.
"""

import json
import logging
import re
from typing import List, Dict, Any
from .llm_client import LMStudioClient

logger = logging.getLogger(__name__)


class ConversationAnalyzer:
    """
    Analyzes conversations using LLM to extract insights.
    """
    
    def __init__(self):
        self.llm_client = LMStudioClient()
    
    def generate_summary(self, messages: List[Dict]) -> str:
        """
        Generate concise summary of conversation.
        
        Args:
            messages: List of message dicts with 'sender' and 'content'
        
        Returns:
            Summary text (2-3 sentences)
        """
        if not messages:
            return "No messages to summarize."
        
        # Format conversation
        conversation_text = self._format_messages(messages)
        
        prompt = f"""Summarize the following conversation in 2-3 clear, concise sentences. Focus on the main topics discussed and key points.

Conversation:
{conversation_text}

Summary:"""
        
        try:
            response = self.llm_client.chat_completion(
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that creates clear, concise summaries."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            summary = response['choices'][0]['message']['content'].strip()
            logger.info(f"Generated summary: {len(summary)} chars")
            return summary
        
        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            return "Summary generation failed. Please try again."
    
    def extract_key_topics(self, messages: List[Dict], max_topics: int = 5) -> List[str]:
        """
        Extract main topics from conversation.
        
        Args:
            messages: List of message dicts
            max_topics: Maximum number of topics to extract
        
        Returns:
            List of topic strings
        """
        if not messages:
            return []
        
        conversation_text = self._format_messages(messages)
        
        prompt = f"""Extract the {max_topics} main topics discussed in this conversation. Return ONLY a JSON array of topic strings, nothing else.

Conversation:
{conversation_text}

Topics (JSON array):"""
        
        try:
            response = self.llm_client.chat_completion(
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that extracts topics. Return only valid JSON arrays."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=100
            )
            
            content = response['choices'][0]['message']['content'].strip()
            
            # Try to parse JSON
            try:
                topics = json.loads(content)
                if isinstance(topics, list):
                    logger.info(f"Extracted {len(topics)} topics")
                    return topics[:max_topics]
            except json.JSONDecodeError:
                # Fallback: extract from text
                topics = self._extract_topics_fallback(content, max_topics)
                return topics
        
        except Exception as e:
            logger.error(f"Failed to extract topics: {str(e)}")
            return []
        
        return []
    
    def analyze_sentiment(self, text: str) -> float:
        """
        Analyze sentiment of text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Sentiment score from -1 (negative) to 1 (positive)
        """
        if not text or not text.strip():
            return 0.0
        
        prompt = f"""Analyze the sentiment of this text and rate it on a scale from -1 (very negative) to 1 (very positive). Return ONLY a single number between -1 and 1, nothing else.

Text: {text}

Sentiment score:"""
        
        try:
            response = self.llm_client.chat_completion(
                messages=[
                    {"role": "system", "content": "You are a sentiment analysis assistant. Return only a number between -1 and 1."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=10
            )
            
            content = response['choices'][0]['message']['content'].strip()
            
            # Extract number from response
            score = self._extract_number(content)
            
            # Clamp to valid range
            score = max(-1.0, min(1.0, score))
            
            logger.debug(f"Sentiment score: {score}")
            return score
        
        except Exception as e:
            logger.error(f"Failed to analyze sentiment: {str(e)}")
            return 0.0
    
    def extract_action_items(self, messages: List[Dict]) -> List[Dict[str, str]]:
        """
        Extract actionable items from conversation.
        
        Args:
            messages: List of message dicts
        
        Returns:
            List of action item dicts with 'action' and 'context'
        """
        if not messages:
            return []
        
        conversation_text = self._format_messages(messages)
        
        prompt = f"""Extract any action items, tasks, or commitments mentioned in this conversation. Return as a JSON array with format: [{{"action": "...", "context": "..."}}, ...]. If none found, return empty array [].

Conversation:
{conversation_text}

Action Items (JSON):"""
        
        try:
            response = self.llm_client.chat_completion(
                messages=[
                    {"role": "system", "content": "You extract action items from conversations. Return only valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=200
            )
            
            content = response['choices'][0]['message']['content'].strip()
            
            try:
                action_items = json.loads(content)
                if isinstance(action_items, list):
                    logger.info(f"Extracted {len(action_items)} action items")
                    return action_items
            except json.JSONDecodeError:
                pass
        
        except Exception as e:
            logger.error(f"Failed to extract action items: {str(e)}")
        
        return []
    
    def _format_messages(self, messages: List[Dict]) -> str:
        """Format messages for LLM input."""
        formatted = []
        for msg in messages:
            sender = msg.get('sender', 'unknown').upper()
            content = msg.get('content', '')
            formatted.append(f"{sender}: {content}")
        
        return "\n".join(formatted)
    
    def _extract_topics_fallback(self, text: str, max_topics: int) -> List[str]:
        """Fallback topic extraction from text."""
        # Try to find quoted strings or bullet points
        topics = []
        
        # Look for quoted strings
        quoted = re.findall(r'"([^"]+)"', text)
        topics.extend(quoted)
        
        # Look for bullet points or numbered lists
        bullets = re.findall(r'[-•*]\s*(.+)', text)
        topics.extend(bullets)
        
        # Look for lines starting with numbers
        numbered = re.findall(r'\d+\.\s*(.+)', text)
        topics.extend(numbered)
        
        # Clean and return
        topics = [t.strip() for t in topics if t.strip()]
        return topics[:max_topics]
    
    def _extract_number(self, text: str) -> float:
        """Extract first number from text."""
        # Remove any non-numeric characters except . and -
        cleaned = re.sub(r'[^\d.\-]', '', text)
        
        try:
            return float(cleaned)
        except ValueError:
            # Try to find any number in the text
            matches = re.findall(r'-?\d+\.?\d*', text)
            if matches:
                return float(matches[0])
            return 0.0
