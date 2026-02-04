# Endee Semantic Search & RAG

This project demonstrates a semantic search and Retrieval-Augmented Generation (RAG) application using [Endee](https://github.com/EndeeLabs/endee) as the high-performance vector database.

It indexes markdown files from the `data/` directory and allows natural language search queries and AI-generated answers via a CLI.

## Project Overview

- **Vector Database**: Endee (built from source)
- **Embeddings**: Sentence-Transformers (`all-MiniLM-L6-v2`)
- **Generation**: Flan-T5-Small (Local LLM)
- **Interface**: Python CLI

## System Design

1.  **Ingestion**: `indexer.py` reads markdown files, chunks them (implicitly by file), generates embeddings using `SentenceTransformer`, and stores them in Endee along with metadata.
2.  **Storage**: Endee stores the vectors and metadata on disk (using `mdbx` backend).
3.  **Retrieval**: `generator.py` embeds the user query, performs a cosine similarity search in Endee, and retrieves the top matching documents.
4.  **Generation**: The retrieved context is fed into a local `Flan-T5` model to generate a concise answer.

## Setup

### Prerequisites
- macOS (Apple Silicon) or Linux
- Python 3.8+
- CMake & C++ Compiler (for building Endee)

### Installation

1.  **Clone and Build Endee**
    ```bash
    chmod +x setup_endee.sh
    ./setup_endee.sh
    ```

2.  **Install Python Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### 1. Start Endee Server

Open a new terminal tab and run:

```bash
cd endee_src
./run.sh ndd_data_dir=../endee_data
```

### 2. Index Documents

Run the indexer to parse markdown files in `data/` and store their embeddings in Endee.

```bash
python src/indexer.py
```

### 3. Search & Generate (RAG)

Ask questions about your notes:

```bash
python src/generator.py "What is a vector database?"
```

Or perform simple semantic search:

```bash
python src/searcher.py "machine learning database"
```

## Structure
- `data/`: Source markdown files.
- `src/`: Python source code.
    - `indexer.py`: Handles data ingestion.
    - `searcher.py`: Handles query embedding and retrieval.
    - `generator.py`: RAG implementation (Retrieval + Generation).
    - `config.py`: Configuration settings.
- `setup_endee.sh`: Automated build script.
# endee
