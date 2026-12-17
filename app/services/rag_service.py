import chromadb

CHROMA_PATH = "data/chroma_db"
COLLECTION_NAME = "apuntes_curso"

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = chroma_client.get_or_create_collection(name=COLLECTION_NAME)


def index_pdf_chunks(chunks: list[str], source_name: str) -> int:
    if not chunks:
        return 0

    ids = [f"{source_name}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": source_name, "chunk_index": i} for i in range(len(chunks))]

    collection.upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
    )
    return len(chunks)


def search_relevant_context(query: str, n_results: int = 3) -> list[str]:
    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=n_results,
    )
    documents = results.get("documents", [[]])
    return documents[0] if documents else []


def list_indexed_documents() -> list[str]:
    if collection.count() == 0:
        return []

    results = collection.get(include=["metadatas"])
    metadatas = results.get("metadatas", [])
    sources = {meta["source"] for meta in metadatas if meta and "source" in meta}
    return sorted(sources)


def delete_document_chunks(source_name: str) -> int:
    if collection.count() == 0:
        return 0

    existing = collection.get(where={"source": source_name})
    ids_to_delete = existing.get("ids", [])

    if not ids_to_delete:
        return 0

    collection.delete(where={"source": source_name})
    return len(ids_to_delete)