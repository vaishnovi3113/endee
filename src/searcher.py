import sys
import os
import time

from sentence_transformers import SentenceTransformer
from endee import Endee
from rich.console import Console
from rich.table import Table

# Add src to path if running from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import config

console = Console()

def main():
    if len(sys.argv) < 2:
        console.print("[bold red]Usage: python src/searcher.py \"your query here\"[/bold red]")
        return

    query = sys.argv[1]
    
    # 1. Load Model
    # console.print(f"Loading embedding model: {config.MODEL_NAME}...")
    model = SentenceTransformer(config.MODEL_NAME)

    # 2. Embed Query
    query_vector = model.encode([query])[0]

    # 3. Connect to Endee
    client = Endee()
    # client.set_base_url(config.ENDEE_URL)

    # 4. Search
    try:
        index = client.get_index(config.COLLECTION_NAME)
    except Exception:
        console.print(f"[bold red]Index '{config.COLLECTION_NAME}' not found. Did you run indexer.py?[/bold red]")
        return

    start_time = time.time()
    results = index.query(
        vector=query_vector.tolist(),
        top_k=5
    )
    duration = time.time() - start_time

    # 5. Display Results
    console.print(f"\n[bold green]Results for:[/bold green] '{query}' ({duration:.4f}s)\n")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Score", style="dim", width=12)
    table.add_column("ID", style="cyan", width=20)
    table.add_column("Content Snippet", justify="left")

    for res in results:
        # res structure depends on SDK, usually has .id, .score, .metadata/meta
        # Let's inspect what we get. Assuming object or dict access.
        # Based on docs: results = index.query(...)
        # We might need to adjust based on actual return type if it's a list of objects or dicts
        
        # Safe access helper
        def get_attr(obj, attr):
            if isinstance(obj, dict): return obj.get(attr)
            return getattr(obj, attr, None)

        score = get_attr(res, 'score')
        doc_id = get_attr(res, 'id')
        meta = get_attr(res, 'meta') or {}
        content = meta.get('content', '') or ''
        
        snippet = content[:200].replace('\n', ' ') + "..." if len(content) > 200 else content
        
        table.add_row(f"{score:.4f}", str(doc_id), snippet)

    console.print(table)

if __name__ == "__main__":
    main()
