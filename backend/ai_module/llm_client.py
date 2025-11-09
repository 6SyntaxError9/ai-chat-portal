"""
LM Studio client for local LLM inference.
Handles chat completions and embeddings generation.
"""

import requests
import json
import logging
from typing import List, Dict, Any, Generator, Optional
from django.conf import settings

logger = logging.getLogger(__name__)


class LMStudioClient:
    """
    Client for interacting with LM Studio local LLM server.
    Compatible with OpenAI API format.
    """
    
    def __init__(self):
        self.base_url = getattr(settings, 'LM_STUDIO_BASE_URL', 'http://localhost:1234')
        self.model_id = getattr(settings, 'LM_STUDIO_MODEL', 'qwen2.5-coder-7b-instruct')
        self.embeddings_model = getattr(settings, 'LM_STUDIO_EMBEDDINGS_MODEL', 'nomic-ai/nomic-embed-text-v1.5-GGUF')
        self.timeout = 60  # seconds
    
    def check_server_status(self) -> bool:
        """Check if LM Studio server is running."""
        try:
            response = requests.get(f"{self.base_url}/v1/models", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False
    
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 500,
        stream: bool = False,
        top_p: float = 0.95,
        frequency_penalty: float = 0.0,
        presence_penalty: float = 0.0,
    ) -> Dict[str, Any] | Generator[str, None, None]:
        """
        Generate chat completion using LM Studio.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            top_p: Nucleus sampling parameter
            frequency_penalty: Frequency penalty (-2 to 2)
            presence_penalty: Presence penalty (-2 to 2)
        
        Returns:
            Dict with completion or Generator for streaming
        """
        endpoint = f"{self.base_url}/v1/chat/completions"
        
        payload = {
            "model": self.model_id,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": stream,
            "top_p": top_p,
            "frequency_penalty": frequency_penalty,
            "presence_penalty": presence_penalty,
        }
        
        try:
            logger.debug(f"Sending chat completion request to LM Studio")
            response = requests.post(
                endpoint,
                json=payload,
                stream=stream,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            if stream:
                return self._stream_response(response)
            else:
                result = response.json()
                logger.debug(f"Received completion: {len(result['choices'][0]['message']['content'])} chars")
                return result
        
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to LM Studio. Ensure it's running on port 1234")
            raise ConnectionError("LM Studio is not running. Please start the server.")
        except requests.exceptions.Timeout:
            logger.error("LM Studio request timed out")
            raise TimeoutError("Request to LM Studio timed out")
        except requests.exceptions.RequestException as e:
            logger.error(f"LM Studio request failed: {str(e)}")
            raise RuntimeError(f"LM Studio request failed: {str(e)}")
    
    def _stream_response(self, response) -> Generator[str, None, None]:
        """Stream response from LM Studio."""
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith('data: '):
                    data_str = line_str[6:]  # Remove 'data: ' prefix
                    if data_str.strip() == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if 'choices' in data and len(data['choices']) > 0:
                            delta = data['choices'][0].get('delta', {})
                            content = delta.get('content', '')
                            if content:
                                yield content
                    except json.JSONDecodeError:
                        continue
    
    def get_embeddings(
        self,
        text: str | List[str],
        model: Optional[str] = None
    ) -> List[float] | List[List[float]]:
        """
        Generate embeddings for text using LM Studio.
        
        Args:
            text: Single text string or list of texts
            model: Optional model override
        
        Returns:
            Single embedding vector or list of embeddings
        """
        endpoint = f"{self.base_url}/v1/embeddings"
        
        is_batch = isinstance(text, list)
        input_text = text if is_batch else [text]
        
        payload = {
            "model": model or self.embeddings_model,
            "input": input_text
        }
        
        try:
            logger.debug(f"Generating embeddings for {len(input_text)} text(s)")
            response = requests.post(endpoint, json=payload, timeout=self.timeout)
            response.raise_for_status()
            
            result = response.json()
            embeddings = [item['embedding'] for item in result['data']]
            
            logger.debug(f"Generated {len(embeddings)} embedding(s) of dimension {len(embeddings[0])}")
            
            return embeddings if is_batch else embeddings[0]
        
        except requests.exceptions.ConnectionError:
            logger.error("Cannot connect to LM Studio embeddings endpoint")
            raise ConnectionError("LM Studio embeddings not available")
        except requests.exceptions.RequestException as e:
            logger.error(f"Embeddings request failed: {str(e)}")
            raise RuntimeError(f"Embeddings generation failed: {str(e)}")
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List available models in LM Studio."""
        try:
            response = requests.get(f"{self.base_url}/v1/models", timeout=5)
            response.raise_for_status()
            return response.json()['data']
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to list models: {str(e)}")
            return []
