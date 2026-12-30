def chunk_text(text):
    chunks = []
    for chunk in text.split("\n\n"):    # cut at blank lines
        chunk = chunk.strip()           # remove spaces and newlines at the ends
        if chunk:                       # skip it if nothing is left
            chunks.append(chunk)
    return chunks