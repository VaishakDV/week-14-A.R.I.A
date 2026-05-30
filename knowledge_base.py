import chromadb
from sentence_transformers import SentenceTransformer
from datetime import datetime


class KnowledgeBase:
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.client = chromadb.PersistentClient(path="./chroma_db")
        self.collection = self.client.get_or_create_collection(
            name="aria_knowledge"
        )

    def store(self, topic, content, source_url, session_id):
        embedding = self.model.encode(content).tolist()
        doc_id = f"{session_id}_{hash(content) % 100000}"

        self.collection.add(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                "topic": topic,
                "source": source_url,
                "session_id": session_id,
                "timestamp": datetime.now().isoformat()
            }]
        )

    def query(self, question, n_results=5):
        embedding = self.model.encode(question).tolist()

        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=n_results
        )

        chunks = []
        for i, doc in enumerate(results["documents"][0]):
            chunks.append({
                "text": doc,
                "source": results["metadatas"][0][i]["source"],
                "topic": results["metadatas"][0][i]["topic"],
                "timestamp": results["metadatas"][0][i]["timestamp"]
            })

        return chunks

    def get_topics(self):
        try:
            results = self.collection.get()
            topics = list(set([
                m["topic"] for m in results["metadatas"]
            ]))
            return topics
        except Exception:
            return []