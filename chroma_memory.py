# chroma_memory.py
import os
from sentence_transformers import SentenceTransformer
import chromadb
from typing import List, Dict, Any


class ChromaMemory:
    """
    Wrapper around ChromaDB using sentence-transformers for embeddings.
    Stores 'memories' as text + metadata and allows similarity retrieval.
    """

    def __init__(self, persist_directory: str = "./chroma_db", collection_name: str = "farm_memories"):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")  # lightweight, efficient
        self.persist_directory = persist_directory
        os.makedirs(self.persist_directory, exist_ok=True)

        # ✅ New API client
        self.client = chromadb.PersistentClient(path=self.persist_directory)

        # Check if collection exists, else create
        collections = [c.name for c in self.client.list_collections()]
        if collection_name in collections:
            self.col = self.client.get_collection(collection_name)
        else:
            self.col = self.client.create_collection(name=collection_name)

    def embed(self, texts: List[str]):
        """Generate embeddings from texts"""
        return self.model.encode(texts, show_progress_bar=False).tolist()

    def _flatten_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure metadata values are only str, int, float, bool, or None.
        Converts nested dicts/NumPy types to str/float.
        """
        flat_meta = {}
        for k, v in metadata.items():
            if isinstance(v, (str, int, float, bool)) or v is None:
                flat_meta[k] = v
            else:
                try:
                    import numpy as np
                    if isinstance(v, (np.integer, np.floating)):
                        flat_meta[k] = float(v)
                        continue
                except ImportError:
                    pass
                # fallback: store as string
                flat_meta[k] = str(v)
        return flat_meta

    def add_memory(self, id: str, text: str, metadata: Dict[str, Any]):
        """Store memory with embeddings + metadata"""
        emb = self.embed([text])[0]
        metadata = self._flatten_metadata(metadata)
        self.col.upsert(
            ids=[id],
            embeddings=[emb],
            metadatas=[metadata],
            documents=[text]
        )

    def query(self, text: str, n_results: int = 5):
        """Query similar memories"""
        emb = self.embed([text])[0]
        results = self.col.query(
            query_embeddings=[emb],
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        return results

    def get_all(self):
        """
        Return all stored memories.
        Note: 'ids' are always returned by default, no need to include them.
        """
        try:
            results = self.col.get(include=["documents", "metadatas"])

            # ✅ Debug printing
            print("\n[DEBUG] get_all() results:")
            print(f"IDs: {results.get('ids', [])}")
            print(f"Documents: {results.get('documents', [])}")
            print(f"Metadatas: {results.get('metadatas', [])}\n")

            return results

        except Exception as e:
            print(f"[ERROR] Failed to fetch from Chroma: {e}")
            return {"ids": [], "documents": [], "metadatas": []}
