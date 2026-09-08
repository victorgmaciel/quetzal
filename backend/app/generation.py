from openai import OpenAI
from typing import List, Dict

client = OpenAI()  # reads OPENAI_API_KEY from env automatically

CHAT_MODEL = "gpt-4o-mini"  # cheap, fast, good enough for this use case


def build_context(matches: List[str], sources: List[Dict]) -> str:
    """
    Formats retrieved chunks into a numbered context block the LLM can cite from.
    """
    context_parts = []
    for i, (text, source) in enumerate(zip(matches, sources), start=1):
        label = (
            f"[Source {i}: {source['source_filename']}, page {source['page_number']}]"
        )
        context_parts.append(f"{label}\n{text}")
    return "\n\n".join(context_parts)


def generate_answer(question: str, matches: List[str], sources: List[Dict]) -> str:
    """
    Sends the question + retrieved context to the LLM and returns a cited answer.
    """
    context = build_context(matches, sources)

    system_prompt = (
        "You are a helpful document assistant. Answer the user's question using ONLY "
        "the provided source excerpts below. If the answer isn't in the sources, say so "
        "clearly rather than guessing. When you use information from a source, cite it "
        "inline using its bracket label, e.g. [Source 1]."
    )

    user_prompt = f"Sources:\n\n{context}\n\nQuestion: {question}"

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    return response.choices[0].message.content
