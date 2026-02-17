from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_answer(context: str, query: str) -> str:
    prompt = f"""
You are an HR policy assistant.

Answer the user's question strictly using the context below.
If the answer is not in the context, say: "Not found in policy."

Context:
{context}

Question:
{query}
"""

    response = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
        max_output_tokens=300,
    )

    return response.output_text.strip()
