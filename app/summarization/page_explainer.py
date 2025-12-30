from summarization.web_summary import generate_summary as groq_generate
from summarization.local_summary import generate_summary as local_generate


def explain_page(results, page_num: int):
    """
    Explain a single page in simple language
    """

    if not results:
        return "No content found on this page."

    context = "\n\n".join(
        f"{r['text']}" for r in results
    )
    context = context[:6000]

    prompt = f"""
You are an expert tutor.

Explain the content of page {page_num} in simple language.
Use examples where possible.
Avoid jargon.
Explain as if teaching a beginner.

Context:
{context}
"""

    try:
        explanation = groq_generate(prompt, query="")
        source = "Groq"
    except Exception:
        explanation = local_generate(prompt)
        source = "Local model"

    return f"{explanation}\n\n(Source: Page {page_num}, Generated via {source})"
