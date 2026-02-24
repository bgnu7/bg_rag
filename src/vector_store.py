import json
import os
import numpy as np
import ollama

VECTOR_FILE = "vector_store.json"

def load_store():
    if not os.path.exists(VECTOR_FILE):
        return []
    with open(VECTOR_FILE, "r") as f:
        data = json.load(f)
    for item in data:
        item["embedding"] = np.array(item["embedding"])
    return data

def save_store(store):
    serializable = []
    for item in store:
        serializable.append({
            "text": item["text"],
            "source": item["source"],
            "embedding": item["embedding"].tolist()
        })
    with open(VECTOR_FILE, "w") as f:
        json.dump(serializable, f, indent=2)

def embed(text):
    resp = ollama.embeddings(model="llama3.1", prompt=text)
    return np.array(resp["embedding"])

def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

#def search(store, query, top_k=5):
#    q_emb = embed(query)
#    scored = []

#    for item in store:
#        score = cosine(q_emb, item["embedding"])
#        scored.append((score, item))

#    scored.sort(key=lambda x: x[0], reverse=True)
#    return [item for score, item in scored[:top_k]]


def rule_score(text):
    score = 0.0

    # Boost if the chunk contains animals (first-name candidates)
    animals = ["otter", "eagle", "iguana", "owl", "urchin", "antelope"]
    if any(a.lower() in text.lower() for a in animals):
        score += 0.3

    # Boost if the chunk contains countries (surname candidates)
    countries = ["france", "ireland", "india", "uganda", "oman", "egypt"]
    if any(c.lower() in text.lower() for c in countries):
        score += 0.3

    # Penalise forbidden surname
    if "usa" in text.lower():
        score -= 1.0

    return score

def search(store, query, top_k=5): #no fitlering now, instead scoring if things look similar
    q_emb = embed(query)
    scored = []

    for item in store:
        base_score = cosine(q_emb, item["embedding"])
        rule_bonus = rule_score(item["text"])
        final_score = base_score + rule_bonus

        scored.append((final_score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for score, item in scored[:top_k]]

def search_nofilter(store, query, top_k=8, min_score=0.3):
    q_emb = embed(query)
    scored = []

    for item in store:
        score = cosine(q_emb, item["embedding"])
        scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    filtered = [item for score, item in scored if score >= min_score]
    return filtered[:top_k]

def chunk_is_rule_compliant(chunk_text):
    prompt = f"""
Here are the rules:

1. First names must start with a vowel.
2. First names must be animals.
3. Surnames must be countries.
4. USA is forbidden.

Does the following text violate any rule?

TEXT:
{chunk_text}

Respond ONLY with YES or NO.
"""

    resp = ollama.chat(
        model="llama3.1",
        messages=[{"role": "user", "content": prompt}],
        options={"temperature": 0}
    )

    return resp["message"]["content"].strip().upper() == "NO"

def search_rulecompliant(store, query, top_k=5):
    q_emb = embed(query)
    scored = []

    for item in store:
        if not chunk_is_rule_compliant(item["text"]):
        #if not rule_filter(item["text"]):
            print(f"Rule filtered - {item["text"]} item.")
            continue  # skip rule-breaking chunks

        score = cosine(q_emb, item["embedding"])
        scored.append((score, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [item for score, item in scored[:top_k]]

def rule_filter(text):
    # Forbidden surname
    if "USA" in text:
        return False

    # If the text contains obvious violations, skip it
    # (You can expand this list as needed)
    forbidden_first_names = ["John", "Mike", "Sarah", "Tom"]
    for name in forbidden_first_names:
        if name in text:
            return False

    return True
