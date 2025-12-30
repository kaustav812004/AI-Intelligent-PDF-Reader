def chunk_text(text, chunk_size=120, overlap=30):
    words = text.split()
    chunks = [] 
    
    if not words:
        return chunks
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size-overlap
    
    return chunks