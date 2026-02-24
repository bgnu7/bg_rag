#def chunk_text(text, chunk_size=500):
    #words = text.split()
    #for i in range(0, len(words), chunk_size):
    #    yield " ".join(words[i:i + chunk_size])

def chunk_text(text, chunk_size=20, overlap=5): #200,50
    words = text.split()
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        yield chunk
        start += chunk_size - overlap
