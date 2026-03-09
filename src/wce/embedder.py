"""WhatsApp Context Extractor - Create embeddings."""

import os
import json
from typing import List, Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class Embedder:
    """Create embeddings for messages."""

    def __init__(self, provider: str = None):
        self.provider = provider or os.getenv('EMBEDDER', 'ollama')

        if self.provider == 'ollama':
            self.model = os.getenv('OLLAMA_MODEL', 'nomic-embed-text')
            self.base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        elif self.provider == 'minimax':
            self.api_key = os.getenv('MINIMAX_API_KEY', '')
            self.model = 'embo-01-sea'

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for a list of texts."""
        if self.provider == 'ollama':
            return self._embed_ollama(texts)
        elif self.provider == 'minimax':
            return self._embed_minimax(texts)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")

    def _embed_ollama(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings using Ollama."""
        import requests

        embeddings = []
        for text in texts:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={'model': self.model, 'prompt': text}
            )
            if response.status_code == 200:
                embeddings.append(response.json()['embedding'])
            else:
                # Return zero vector on error
                embeddings.append([0.0] * 768)

        return embeddings

    def _embed_minimax(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings using MiniMax API."""
        import requests

        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }

        embeddings = []
        for text in texts:
            response = requests.post(
                'https://api.minimax.chat/v1/text/embeddings',
                headers=headers,
                json={
                    'model': self.model,
                    'texts': [text]
                }
            )
            if response.status_code == 200:
                data = response.json()
                embeddings.append(data['data'][0]['embedding'])
            else:
                embeddings.append([0.0] * 1024)

        return embeddings

    def embed_message(self, message) -> List[float]:
        """Create embedding for a single message."""
        # Combine relevant fields
        text = f"{message.author}: {message.content}"
        if message.message_type != 'info':
            text = f"[{message.message_type.upper()}] {text}"

        embeddings = self.embed_texts([text])
        return embeddings[0] if embeddings else None
