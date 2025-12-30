import os 
from dotenv import load_dotenv
from groq import Groq
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("MODEL")
client = Groq(api_key=GROQ_API_KEY)

def generate_summary(context: str, query: str) -> str:
    if not context.strip():
        return "No relevant content found to generate a summary."
    
    prompt = f"""
    You are an expert summarization AI. Given the following context from a 
    PDF document, generatea concise and 
    informative summary that addresses the user's query for:
    "{query}"

    Context: {context}
    
    Rules:
    - Do not fabricate information. Only use the provided context.
    - Explain clearly
    - Keep the summary under 300 words.
    - Do not halucinate or give this code variable names.
    - Just use the given context and generate information according to the query.
    """
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role":"user", "content": prompt}],
        temperature=0.3
    )
    return response.choices[0].message.content.strip()
