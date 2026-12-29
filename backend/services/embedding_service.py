
import os
from pathlib import Path
from core.ai_usage_limiter import check_ai_usage
import numpy as np

from dotenv import load_dotenv

from google import genai
from google.genai import types


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


def get_embedding_model():

    return os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        "gemini-embedding-001"
    )


def generate_embeddings(
    texts,
    task_type="RETRIEVAL_DOCUMENT"
):

    if not texts:
        return []

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key missing")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=120000
        )
    )

    embeddings = []

    batch_size = 20

    for i in range(0, len(texts), batch_size):

        batch = texts[i:i + batch_size]

        # Check AI usage before every embedding API call
        check_ai_usage()

        response = client.models.embed_content(
            model=get_embedding_model(),
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=768
            )
        )

        if len(response.embeddings) != len(batch):

            raise ValueError(
                "Unexpected embedding response"
            )

        for item in response.embeddings:

            vector = np.asarray(
                item.values,
                dtype=float
            )

            if vector.size != 768:

                raise ValueError(
                    "Unexpected embedding dimensions"
                )

            norm = np.linalg.norm(vector)

            if not np.isfinite(norm) or norm == 0:

                raise ValueError(
                    "Invalid embedding vector"
                )

            vector = vector / norm

            embeddings.append(vector.tolist())

    return embeddings


def generate_embedding(
    text,
    task_type="RETRIEVAL_QUERY"
):

    return generate_embeddings(
        [text],
        task_type
    )[0]


def cosine_similarity(vector_a, vector_b):

    a = np.asarray(vector_a, dtype=float)

    b = np.asarray(vector_b, dtype=float)

    if a.shape != b.shape:
        return -1.0

    denominator = (
        np.linalg.norm(a)
        * np.linalg.norm(b)
    )

    if denominator == 0:
        return 0.0

    return float(
        np.dot(a, b) / denominator
    )


if __name__ == "__main__":

    text = input("Enter text: ")

    vector = generate_embedding(text)

    print("Embedding generated successfully")

    print("Dimensions:", len(vector))

    print("First 5 values:", vector[:5])
