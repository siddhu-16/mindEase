"""
Gemini AI client service for chatbot responses.
"""

import logging
import os
import google.generativeai as genai
from django.conf import settings
from typing import List, Dict, Optional
from django.core.exceptions import ImproperlyConfigured

logger = logging.getLogger(__name__)


class GeminiClientError(Exception):
    """Custom exception for Gemini API errors."""
    pass


class GeminiClient:
    """Client for interacting with Google's Gemini AI API."""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-1.5-flash"):
        """
        Initialize the Gemini client.
        
        Args:
            api_key: API key for Gemini. If not provided, will try to get from settings.
            model: Model name to use for generation.
        """
        self.api_key = api_key or getattr(settings, 'GEMINI_API_KEY', None)
        self.model = model
        
        if not self.api_key:
            raise ImproperlyConfigured(
                "GEMINI_API_KEY is not set. Please set this environment variable."
            )
        
        genai.configure(api_key=self.api_key)
        self.model_instance = genai.GenerativeModel(
            model_name=self.model,
            generation_config={
                "temperature": 0.7,
                "max_output_tokens": 500,
            }
        )
    
    def get_response(
        self, 
        messages: List[Dict[str, str]], 
        temperature: float = 0.7, 
        max_tokens: int = 500
    ) -> str:
        """
        Get a response from the Gemini API.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content' keys.
            temperature: Controls randomness in generation (0.0 to 1.0).
            max_tokens: Maximum number of tokens in the response.
            
        Returns:
            The AI's response text.
            
        Raises:
            GeminiClientError: If there's an error with the API request.
        """
        try:
            # Convert messages to Gemini format and filter out system messages
            contents = []
            for msg in messages:
                if msg["role"] != "system":  # Gemini doesn't support system role
                    contents.append({"role": msg["role"], "parts": [msg["content"]]})
            
            if len(contents) < 1:
                raise GeminiClientError("At least 1 user message required")
            
            # Start chat with history (excluding the last message)
            history = contents[:-1] if len(contents) > 1 else []
            latest_message = contents[-1]["parts"]
            
            # Create generation config for this request
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
            
            chat = self.model_instance.start_chat(history=history)
            response = chat.send_message(latest_message, generation_config=generation_config)
            
            return response.text
            
        except Exception as e:
            logger.exception("Gemini API request failed")
            raise GeminiClientError(f"Gemini API request failed: {str(e)}") from e


def get_chatbot_response(
    messages: List[Dict[str, str]], 
    model: str = "gemini-1.5-flash", 
    temperature: float = 0.7, 
    max_tokens: int = 500
) -> str:
    """
    Convenience function to get chatbot response.
    
    Args:
        messages: List of message dictionaries.
        model: Model name to use.
        temperature: Generation temperature.
        max_tokens: Maximum response tokens.
        
    Returns:
        The AI's response text.
    """
    try:
        client = GeminiClient(model=model)
        return client.get_response(messages, temperature, max_tokens)
    except Exception as e:
        logger.error(f"Failed to get chatbot response: {e}")
        return "I apologize, but I'm having trouble processing your request right now. Please try again later."