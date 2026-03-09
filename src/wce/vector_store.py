"""WhatsApp Context Extractor - ChromaDB vector store."""

import chromadb
from typing import List, Dict, Optional
from datetime import datetime


class VectorStore:
    """ChromaDB vector store for WhatsApp messages."""

    def __init__(self, persist_directory: str = "./chroma_db"):
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collections = {}

    def get_or_create_collection(self, name: str):
        """Get or create a collection."""
        if name not in self.collections:
            self.collections[name] = self.client.get_or_create_collection(
                name=name,
                metadata={"description": f"WhatsApp chat: {name}"}
            )
        return self.collections[name]

    def add_messages(self, collection_name: str, messages: List, embeddings: List[List[float]]):
        """Add messages to the vector store."""
        collection = self.get_or_create_collection(collection_name)

        ids = []
        documents = []
        metadatas = []

        for i, (msg, embedding) in enumerate(zip(messages, embeddings)):
            msg_id = f"msg_{msg.timestamp.strftime('%Y%m%d%H%M%S')}_{i}"
            ids.append(msg_id)

            # Document text for embedding
            documents.append(f"{msg.author}: {msg.content}")

            # Metadata
            metadatas.append({
                'author': msg.author,
                'timestamp': msg.timestamp.isoformat(),
                'message_type': msg.message_type,
                'is_decision': str(msg.is_decision),
                'is_task': str(msg.is_task),
                'links': ','.join(msg.links) if msg.links else ''
            })

        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def search(self, collection_name: str, query_embedding: List[float], k: int = 5,
               filter_type: str = None) -> List[Dict]:
        """Search for similar messages."""
        collection = self.get_or_create_collection(collection_name)

        # Build where clause for filtering
        where = None
        if filter_type:
            where = {"message_type": filter_type}

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=where
        )

        # Format results
        formatted = []
        for i in range(len(results['ids'][0])):
            formatted.append({
                'id': results['ids'][0][i],
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if 'distances' in results else None
            })

        return formatted

    def get_by_type(self, collection_name: str, message_type: str) -> List[Dict]:
        """Get all messages of a specific type."""
        collection = self.get_or_create_collection(collection_name)

        results = collection.get(where={"message_type": message_type})

        formatted = []
        for i in range(len(results['ids'])):
            formatted.append({
                'id': results['ids'][i],
                'content': results['documents'][i],
                'metadata': results['metadatas'][i]
            })

        return formatted

    def get_decisions(self, collection_name: str) -> List[Dict]:
        """Get all decision messages."""
        collection = self.get_or_create_collection(collection_name)

        results = collection.get(where={"is_decision": "True"})

        formatted = []
        for i in range(len(results['ids'])):
            formatted.append({
                'content': results['documents'][i],
                'metadata': results['metadatas'][i]
            })

        return formatted

    def get_tasks(self, collection_name: str) -> List[Dict]:
        """Get all task messages."""
        collection = self.get_or_create_collection(collection_name)

        results = collection.get(where={"is_task": "True"})

        formatted = []
        for i in range(len(results['ids'])):
            formatted.append({
                'content': results['documents'][i],
                'metadata': results['metadatas'][i]
            })

        return formatted

    def export_markdown(self, collection_name: str) -> str:
        """Export collection to markdown format."""
        collection = self.get_or_create_collection(collection_name)
        results = collection.get()

        md = f"# WhatsApp Chat: {collection_name}\n\n"

        # Group by date
        by_date = {}
        for i in range(len(results['ids'])):
            meta = results['metadatas'][i]
            date = meta.get('timestamp', '')[:10]
            if date not in by_date:
                by_date[date] = []
            by_date[date].append({
                'content': results['documents'][i],
                'metadata': meta
            })

        for date in sorted(by_date.keys(), reverse=True):
            md += f"## {date}\n\n"
            for msg in by_date[date]:
                meta = msg['metadata']
                content = msg['content']
                msg_type = meta.get('message_type', 'info')

                # Add badge for special types
                prefix = ""
                if meta.get('is_decision') == 'True':
                    prefix = "✅ "
                elif meta.get('is_task') == 'True':
                    prefix = "📋 "

                md += f"**{meta.get('author', 'Unknown')}**: {prefix}{content}\n\n"

        return md
