import re
import time
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ENTERPRISE_DOCS = [
    {
        "doc_id": "DOC-001",
        "title": "MLOps Continuous Training (CT) Architecture",
        "content": (
            "Continuous Training (CT) automatically retrains production machine learning models "
            "when data drift or concept drift exceeds defined thresholds (e.g., drifted feature "
            "share >= 30%). Quality gates validate accuracy and F1 before promoting challenger models."
        ),
    },
    {
        "doc_id": "DOC-002",
        "title": "Kubernetes Canary Rollouts & Autoscaling",
        "content": (
            "Kubernetes deployments use Horizontal Pod Autoscaling (HPA) based on CPU/memory or "
            "custom Prometheus latency metrics. Canary rollouts split 10% of live traffic to the "
            "new model version and automatically roll back if P99 latency exceeds 200ms."
        ),
    },
    {
        "doc_id": "DOC-003",
        "title": "Enterprise RAG Citation Grounding & Guardrails",
        "content": (
            "Production Retrieval-Augmented Generation (RAG) systems enforce strict source citation "
            "grounding to prevent hallucinations. Input guardrails sanitize PII and block prompt "
            "injections prior to vector retrieval and response synthesis."
        ),
    },
]

class GroundedResearchCopilot:
    def __init__(self, documents: list[dict] = ENTERPRISE_DOCS):
        self.documents = documents
        self.vectorizer = TfidfVectorizer(stop_words="english")
        corpus = [f"{d['title']} {d['content']}" for d in self.documents]
        self.doc_vectors = self.vectorizer.fit_transform(corpus)

    def query(self, question: str, top_k: int = 2) -> dict:
        start = time.perf_counter()
        q_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(q_vec, self.doc_vectors).flatten()
        ranked = scores.argsort()[::-1][:top_k]

        retrieved = []
        for idx in ranked:
            if scores[idx] > 0.05:
                doc = self.documents[idx].copy()
                doc["retrieval_score"] = round(float(scores[idx]), 4)
                retrieved.append(doc)

        if not retrieved:
            return {
                "answer": "Insufficient grounded context in knowledge base to answer safely.",
                "citations": [],
                "faithfulness_score": 1.0,
                "grounded": True,
                "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            }

        answer = " ".join(f"{d['content']} [{d['doc_id']}]" for d in retrieved)
        citations = [
            {"doc_id": d["doc_id"], "title": d["title"], "retrieval_score": d["retrieval_score"]}
            for d in retrieved
        ]

        source_tokens = set(re.findall(r"\w+", " ".join(d["content"].lower() for d in retrieved)))
        clean_answer = re.sub(r"\[DOC-\d+\]", "", answer.lower())
        answer_tokens = set(re.findall(r"\w+", clean_answer))
        faithfulness = round(len(source_tokens & answer_tokens) / max(1, len(answer_tokens)), 4)

        return {
            "answer": answer,
            "citations": citations,
            "faithfulness_score": faithfulness,
            "grounded": faithfulness >= 0.75,
            "latency_ms": round((time.perf_counter() - start) * 1000, 2),
        }
