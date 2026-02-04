import glob
import os
import sys
from pathlib import Path
from typing import List, Dict

from sentence_transformers import SentenceTransformer
import requests
from endee import Endee, Precision

# Add src to path if running from root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import config

def load_documents(data_dir: str) -> List[Dict]:
    docs = []
    files = glob.glob(os.path.join(data_dir, "*.md"))
    print(f"Found {len(files)} markdown files in {data_dir}")
    
    for fpath in files:
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
            docs.append({
                "id": Path(fpath).stem,
                "content": content,
                "path": fpath
            })
    return docs

def init_endee():
    print(f"Connecting to Endee at {config.ENDEE_URL}...")
    # The SDK connects to localhost:8080 by default
    client = Endee() 
    # If using custom URL, we might need to set it, but SDK default is usually fine for localhost
    # client.set_base_url(config.ENDEE_URL) 
    
    return client

def main():
    data_dir = "data"
    if len(sys.argv) > 1:
        data_dir = sys.argv[1]

    # 1. Load Documents
    docs = load_documents(data_dir)
    if not docs:
        print("No documents found. Exiting.")
        return

    # 2. Load Model
    print(f"Loading embedding model: {config.MODEL_NAME}...")
    model = SentenceTransformer(config.MODEL_NAME)

    # 3. Create Embeddings
    print("Generating embeddings...")
    contents = [d["content"] for d in docs]
    embeddings = model.encode(contents)

    # 4. Connect to Endee
    client = init_endee()

    # 5. Create Index (if not exists)
    try:
        # Check if index exists by trying to get it
        # Note: SDK behavior might throw if not exists, or return None. 
        # We'll try to create it.
        print(f"Creating index '{config.COLLECTION_NAME}'...")
        client.create_index(
            name=config.COLLECTION_NAME,
            dimension=config.EMBEDDING_DIM,
            space_type="cosine",
            precision=Precision.FP32 # Using FP32 for simplicity, INT8 is also supported
        )
    except Exception as e:
        print(f"Index creation note (maybe already exists): {e}")

    index = client.get_index(config.COLLECTION_NAME)

    # 6. Upsert Data
    print("Indexing documents...")
    items_to_upsert = []
    for i, doc in enumerate(docs):
        items_to_upsert.append({
            "id": doc["id"],
            "vector": embeddings[i].tolist(),
            "meta": {
                "content": doc["content"], # Storing full content for simple RAG/Search
                "path": doc["path"]
            }
        })
    
    # Endee might support batch upsert
    index.upsert(items_to_upsert)
    print(f"Successfully indexed {len(items_to_upsert)} documents.")

if __name__ == "__main__":
    main()
