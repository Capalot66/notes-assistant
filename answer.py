import os

import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

SYSTEM_PROMPT = (
    "You are a study assistant. Answer the student's question using ONLY the lecture "
    "notes provided. Write a short, simple explanation in your own words and mention "
    "the page numbers you used. "
    "Use the same terms and wording the notes use. Do not rename concepts. "
    "If the notes do not contain the answer, reply exactly: "
    "\"I couldn't find that in your lecture notes.\" "
    "Only if the question asks for something the notes do not explain, add one final "
    "line starting with \"Not covered in the notes:\". Otherwise do not add that line. "
    "Do not show your reasoning steps. Do not add facts from outside the notes."
)


def generate_answer(user_q: str, retrieved_passages: list[dict]) -> str:
    """Answer a question using only the retrieved lecture passages."""
    if not user_q.strip():
        return "Please type a question."
    if not retrieved_passages:
        return "I couldn't find that in your lecture notes."

    notes = "\n\n".join(
        f"[{p['source']}, pages {p['page']}]\n{p['text']}" for p in retrieved_passages
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"LECTURE NOTES:\n{notes}\n\nQUESTION: {user_q}"},
    ]
    try:
        reply = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": messages,
                "stream": False,
                "options": {"temperature": 0.2},
            },
            timeout=(5, 300),
        )
        reply.raise_for_status()
        return reply.json()["message"]["content"].strip()
    except requests.exceptions.ConnectionError:
        return "I can't reach Ollama. Is it running?"
    except requests.exceptions.Timeout:
        return "Ollama took too long to answer."
    except Exception as error:
        return f"Something went wrong: {error}"