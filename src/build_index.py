from document_loader import load_documents
from chunker import chunk_text
from vector_store import load_store, save_store, embed


def build_index():
    store = []

    docs = load_documents("documents")
    for filename, text in docs:
        for chunk in chunk_text(text):
            vector = embed(chunk)
            store.append({
                "text": chunk,
                "source": filename,
                "embedding": vector
            })

    save_store(store)
    print(f"Indexed {len(store)} chunks.")

if __name__ == "__main__":
    build_index()
