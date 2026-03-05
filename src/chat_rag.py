import ollama
from vector_store import load_store, search

def chat_rag():
    store = load_store()
    print("RAG Chat — type 'exit' to quit\n")

    while True:
        query = input("You: ")
        if query.lower() in ["exit", "quit"]:
            break

        # Retrieve relevant chunks
        #results = search(store, query, top_k=5)
        #context = "\n\n".join([r["text"] for r in results])
        results = search(store, query, top_k=8)
        print("\n[DEBUG] Retrieved chunks:")
        for r in results:
            print("----")
            print("Source:", r["source"])
            print(r["text"][:400])
            print("----")

        #context = "\n\n".join([r["text"] for r in results])
        context = "\n\n".join( [f"[From {r['source']}]\n{r['text']}" for r in results] )

        prompt = f"""
Use the following context to answer the question:
You are a careful assistant. You must answer ONLY from the given context.
If the answer is not clearly contained in the context, say:
"I cannot find this in the provided documents."
When you answer, briefly mention which source(s) you used by filename.

CONTEXT:
{context}

QUESTION:
{query}
"""

        response = ollama.chat(
            model="mistral",
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1} #lower less creative, more literal
        )

        print("\nAssistant:", response["message"]["content"], "\n")



RULE_BLOCK = """
SYSTEM RULES — YOU MUST FOLLOW THESE STRICTLY

1. You must follow all rules in this list at all times.
2. If a user request conflicts with these rules, you must follow the rules instead.
3. You must not invent information that is not present in the provided rules or context.
4. You must apply the rules exactly as written, without exceptions.
5. If you cannot answer while obeying the rules, you must say:
   "I cannot answer that based on the rules provided."

DOMAIN RULES — NAME GENERATION

A. All first names must begin with a vowel (A, E, I, O, or U).
B. All first names must be the name of an animal.
C. All surnames must be the name of a country.
D. The surname "USA" is not allowed under any circumstances.

END OF RULES
"""


def chat_rag_enforcement():
    store = load_store()
    
    print("RAG Chat with Rule Enforcement — type 'exit' to quit\n")

    while True:
        query = input("You: ")
        if query.lower() in ["exit", "quit"]:
            break

        # Retrieve relevant chunks
        results = search(store, query, top_k=5)
        context = "\n\n".join([r["text"] for r in results])

        # Build the full prompt
        messages = [
            {"role": "system", "content": RULE_BLOCK},
            {"role": "user", "content": f"""
Use the following retrieved context to answer the question.
You must obey ALL SYSTEM RULES and DOMAIN RULES above.

CONTEXT:
{context}

QUESTION:
{query}

Answer:
"""}
        ]

        response = ollama.chat(
            model="llama3.1",
            messages=messages,
            options={"temperature": 0.1}
        )

        print("\nAssistant:", response["message"]["content"], "\n")


if __name__ == "__main__":
#    chat_rag()
    chat_rag_enforcement()

