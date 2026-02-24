import os
from pypdf import PdfReader
from docx import Document

def load_documents(directory="documents"):
    texts = []

    for filename in os.listdir(directory):
        path = os.path.join(directory, filename)

        if filename.endswith(".txt") or filename.endswith(".md"):
            with open(path, "r", encoding="utf-8") as f:
                texts.append((filename, f.read()))

        elif filename.endswith(".pdf"):
            reader = PdfReader(path)
            content = "\n".join(page.extract_text() for page in reader.pages)
            texts.append((filename, content))

        elif filename.endswith(".docx"):
            doc = Document(path)
            content = "\n".join(p.text for p in doc.paragraphs)
            texts.append((filename, content))

    return texts
