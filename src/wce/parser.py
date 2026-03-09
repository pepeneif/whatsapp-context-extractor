"""WhatsApp Context Extractor - Parse WhatsApp exports."""

import re
from datetime import datetime
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from dateutil import parser as date_parser


@dataclass
class Message:
    """Represents a single WhatsApp message."""
    timestamp: datetime
    author: str
    content: str
    message_type: str = "info"
    is_decision: bool = False
    is_task: bool = False
    links: List[str] = None

    def __post_init__(self):
        if self.links is None:
            self.links = []


class WhatsAppParser:
    """Parse WhatsApp chat exports."""

    # Pattern: [date, time] Author: Message
    PATTERN = re.compile(
        r'\[?(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}),?\s*(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AP]M)?)\]?\s*(.+?):\s*(.+)',
        re.MULTILINE
    )

    # Alternative pattern without author
    SIMPLE_PATTERN = re.compile(
        r'\[?(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}),?\s*(\d{1,2}:\d{2}(?::\d{2})?)\]?\s*(.+)',
        re.MULTILINE
    )

    def __init__(self):
        self.messages: List[Message] = []

    def parse_file(self, filepath: str) -> List[Message]:
        """Parse a WhatsApp export file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        return self.parse_content(content)

    def parse_content(self, content: str) -> List[Message]:
        """Parse WhatsApp content string."""
        messages = []

        # Try main pattern first
        for match in self.PATTERN.finditer(content):
            date_str, time_str, author, message = match.groups()

            try:
                # Parse date
                full_date = f"{date_str} {time_str}"
                timestamp = date_parser.parse(full_date, dayfirst=True)

                messages.append(Message(
                    timestamp=timestamp,
                    author=author.strip(),
                    content=message.strip()
                ))
            except Exception:
                continue

        self.messages = messages
        return messages

    def to_dict(self) -> List[Dict]:
        """Convert messages to list of dicts."""
        return [
            {
                'timestamp': m.timestamp.isoformat(),
                'author': m.author,
                'content': m.content,
                'message_type': m.message_type,
                'is_decision': m.is_decision,
                'is_task': m.is_task,
                'links': m.links
            }
            for m in self.messages
        ]
