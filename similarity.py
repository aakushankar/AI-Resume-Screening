from sentence_transformers import SentenceTransformer, util
from typing import List, Tuple

MODEL_NAME = "all-MiniLM-L6-v2"


def load_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_NAME)


def score_resumes(job_description: str, resume_texts: List[str], model: SentenceTransformer = None) -> List[float]:
    if model is None:
        model = load_model()
    try:
        embeddings = model.encode([job_description] + resume_texts, convert_to_tensor=True)
        job_embedding = embeddings[0]
        resume_embeddings = embeddings[1:]
        similarities = util.cos_sim(job_embedding, resume_embeddings)[0]
        return [float(score * 100) for score in similarities]
    except Exception as exc:
        raise RuntimeError(f"Similarity scoring failed: {exc}") from exc
