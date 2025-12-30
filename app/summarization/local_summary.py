from transformers import pipeline

summarizer = pipeline(
    "summarization",
    model="facebook/bart-large-cnn",
    device=-1    #CPU usage (set to 0 or higher for GPU use)
)

def generate_summary(text, max_length=150, min_length=120):
    """
    Use only for short text or when groq is not available.
    Generates a meaningful summary from given text
    """
    if not text.strip():
        return "No content to summarize."
    
    text = text[:4000]
    
    try:
        summary = summarizer(
            text,
            max_length=max_length,
            min_length=min_length,
            do_sample=False
        )
        return summary[0]['summary_text']
    except Exception as e:
        return f"Local summary failed: {str(e)}"