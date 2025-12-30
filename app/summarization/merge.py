def merge_chunks(results, max_chars = 6000):
    """
    results: list of {page, text}
    """
    blocks=[]
    for r in results:
        blocks.append(f"Page {r['page_num']}: \n{r['text']}")
        
    merged= "\n\n".join(blocks)
    return merged[:max_chars]