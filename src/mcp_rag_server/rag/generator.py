from openai import OpenAI

from mcp_rag_server.models import SearchResult


class AnswerGenerator:
    def __init__(self, api_key: str | None, model: str):
        self.model = model
        self.client = OpenAI(api_key=api_key) if api_key else None

    def answer(self, question: str, sources: list[SearchResult]) -> tuple[str, bool]:
        if not sources:
            return (
                "I could not find relevant information in the indexed knowledge base.",
                False,
            )

        context = "\n\n".join(
            f"[Source: {s.source}, chunk {s.chunk_index}, score {s.score:.3f}]\n{s.text}"
            for s in sources
        )

        if self.client is None:
            return (
                "Retrieval succeeded, but no OPENAI_API_KEY is configured. "
                "Use the returned sources as context for your MCP host/LLM.",
                False,
            )

        prompt = f"""You are a retrieval-grounded assistant.
Answer the question using ONLY the supplied context.
If the answer is not supported by the context, say that clearly.
Cite source filenames in parentheses.

Question:
{question}

Context:
{context}
"""

        response = self.client.responses.create(
            model=self.model,
            input=prompt,
        )
        return response.output_text, True
