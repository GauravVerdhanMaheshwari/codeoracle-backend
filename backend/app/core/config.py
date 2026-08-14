import os
import httpx
from typing import List

async def get_embedding(text: str) -> List[float]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        # Fallback dummy zero-vector for testing if no key provided
        return [0.0] * 1536 

    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.openai.com/v1/embeddings",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "input": text,
                "model": "text-embedding-3-small"
            }
        )
        data = response.json()
        return data["data"][0]["embedding"]