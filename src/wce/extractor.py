"""WhatsApp Context Extractor - Extract key information."""

import re
from typing import List, Set
from dataclasses import dataclass

# Keywords for classification
DECISION_KEYWORDS = {
    'decidir', 'decidido', 'decisión', 'aprobado', 'apruebo', 'confirmado',
    'confirmo', 'aprobación', 'acuerdo', 'aceptado', 'ok', 'sí', 'si',
    'hecho', 'listo', 'va', 'vamos', 'perfecto', 'de acuerdo',
    'decided', 'approved', 'confirmed', 'agreed', 'okay', 'done', 'yes',
    # English
    'decided', 'approved', 'confirmed', 'agreed', 'proceed', 'go ahead'
}

TASK_KEYWORDS = {
    'hacer', 'haz', 'hago', 'tarea', 'pendiente', 'pendientes',
    'to-do', 'todo', 'task', 'tasks', 'encargo', 'encargar',
    'responsabilidad', 'necesitamos', 'hay que', 'debería', 'debo',
    'no olvidar', 'recuerda', 'recordar', 'importante', 'prioridad',
    'do', 'make', 'task', 'todo', 'pending', 'remember', 'important',
    # Spanish
    'necesito', 'necesitamos', 'buscar', 'revisar', 'investigar',
    'crear', 'montar', 'configurar', 'instalar', 'setup', 'build'
}

# Links pattern
URL_PATTERN = re.compile(
    r'https?://[^\s<>"{}|\\^`\[\]]+',
    re.IGNORECASE
)


class MessageExtractor:
    """Extract decisions, tasks, and links from messages."""

    def __init__(self):
        self.decision_keywords = DECISION_KEYWORDS
        self.task_keywords = TASK_KEYWORDS

    def is_decision(self, content: str) -> bool:
        """Check if message contains a decision."""
        content_lower = content.lower()
        return any(kw in content_lower for kw in self.decision_keywords)

    def is_task(self, content: str) -> bool:
        """Check if message contains a task."""
        content_lower = content.lower()
        return any(kw in content_lower for kw in self.task_keywords)

    def extract_links(self, content: str) -> List[str]:
        """Extract URLs from content."""
        return URL_PATTERN.findall(content)

    def classify_message(self, content: str) -> str:
        """Classify message type."""
        if self.is_decision(content):
            return 'decision'
        elif self.is_task(content):
            return 'task'
        elif content.strip().endswith('?'):
            return 'question'
        elif len(content) < 20:
            return 'short'
        else:
            return 'info'

    def process_messages(self, messages: List) -> List:
        """Process all messages and add metadata."""
        for msg in messages:
            content = msg.content

            # Add message type
            msg.message_type = self.classify_message(content)

            # Mark decisions
            msg.is_decision = self.is_decision(content)

            # Mark tasks
            msg.is_task = self.is_task(content)

            # Extract links
            msg.links = self.extract_links(content)

        return messages

    def get_decisions(self, messages: List) -> List:
        """Get all decision messages."""
        return [m for m in messages if m.is_decision]

    def get_tasks(self, messages: List) -> List:
        """Get all task messages."""
        return [m for m in messages if m.is_task]

    def get_important_links(self, messages: List) -> List[str]:
        """Get all important links (from decisions/tasks)."""
        links = []
        for msg in messages:
            if msg.is_decision or msg.is_task:
                links.extend(msg.links)
        return list(set(links))
