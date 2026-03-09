"""WhatsApp Context Extractor - CLI."""

import json
import click
from pathlib import Path
from datetime import datetime

from .parser import WhatsAppParser
from .extractor import MessageExtractor
from .embedder import Embedder
from .vector_store import VectorStore


@click.group()
def cli():
    """WhatsApp Context Extractor - Extract context from WhatsApp exports."""
    pass


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output JSON file')
def parse(input_file, output):
    """Parse a WhatsApp export file."""
    click.echo(f"Parsing {input_file}...")

    parser = WhatsAppParser()
    messages = parser.parse_file(input_file)

    click.echo(f"Found {len(messages)} messages")

    # Extract context
    extractor = MessageExtractor()
    messages = extractor.process_messages(messages)

    # Convert to dict
    data = parser.to_dict()

    # Save output
    if output:
        with open(output, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        click.echo(f"Saved to {output}")
    else:
        click.echo(json.dumps(data, indent=2, ensure_ascii=False))


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--collection', '-c', default='whatsapp_chat', help='Collection name')
@click.option('--embedder', '-e', default=None, help='Embedder (ollama/minimax)')
def embed(input_file, collection, embedder):
    """Create embeddings and store in vector DB."""
    click.echo(f"Processing {input_file}...")

    # Parse
    parser = WhatsAppParser()
    messages = parser.parse_file(input_file)

    # Extract
    extractor = MessageExtractor()
    messages = extractor.process_messages(messages)

    click.echo(f"Processed {len(messages)} messages")

    # Create embeddings
    click.echo("Creating embeddings...")
    embedder_instance = Embedder(embedder)

    embeddings = []
    for msg in messages:
        emb = embedder_instance.embed_message(msg)
        embeddings.append(emb)

    # Store in vector DB
    click.echo(f"Storing in ChromaDB (collection: {collection})...")
    vector_store = VectorStore()
    vector_store.add_messages(collection, messages, embeddings)

    click.echo("Done!")


@cli.command()
@click.option('--collection', '-c', default='whatsapp_chat', help='Collection name')
@click.option('--query', '-q', required=True, help='Search query')
@click.option('--k', '-k', default=5, help='Number of results')
@click.option('--type', '-t', default=None, help='Filter by type (decision/task/question)')
@click.option('--embedder', '-e', default=None, help='Embedder (ollama/minimax)')
def search(collection, query, k, type, embedder):
    """Search for messages."""
    # Create query embedding
    embedder_instance = Embedder(embedder)
    query_embedding = embedder_instance.embed_texts([query])[0]

    # Search
    vector_store = VectorStore()
    results = vector_store.search(collection, query_embedding, k=k, filter_type=type)

    click.echo(f"\nFound {len(results)} results:\n")
    for i, r in enumerate(results, 1):
        meta = r['metadata']
        click.echo(f"{i}. [{meta.get('message_type', 'info')}] {meta.get('author', '?')}: {r['content'][:100]}...")
        click.echo(f"   {meta.get('timestamp', '')}\n")


@cli.command()
@click.option('--collection', '-c', default='whatsapp_chat', help='Collection name')
@click.option('--type', '-t', default=None, help='Filter by type (decision/task/question)')
def export(collection, type):
    """Export messages to markdown."""
    vector_store = VectorStore()

    if type == 'decision':
        results = vector_store.get_decisions(collection)
    elif type == 'task':
        results = vector_store.get_tasks(collection)
    else:
        # Export all as markdown
        md = vector_store.export_markdown(collection)
        click.echo(md)
        return

    click.echo(f"# {type.capitalize()}s from {collection}\n")
    for r in results:
        meta = r['metadata']
        click.echo(f"**{meta.get('author', '?')}** ({meta.get('timestamp', '')}):")
        click.echo(f"{r['content']}\n")


@cli.command()
@click.option('--collection', '-c', default='whatsapp_chat', help='Collection name')
def info(collection):
    """Show collection info."""
    vector_store = VectorStore()
    coll = vector_store.get_or_create_collection(collection)

    click.echo(f"Collection: {collection}")
    click.echo(f"Total messages: {coll.count()}")

    # Count by type
    for msg_type in ['decision', 'task', 'question', 'info']:
        results = coll.get(where={'message_type': msg_type})
        click.echo(f"  {msg_type}: {len(results['ids'])}")


if __name__ == '__main__':
    cli()
