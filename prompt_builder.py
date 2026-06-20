def build_prompt(question, documents):

    context = "\n\n".join(
        [
            f"Title: {doc['title']}\n\n{doc['content'][:2000]}"
            for doc in documents
        ]
    )

    prompt = f"""/no_think
<|system|>
You are Invoice Circle Documentation Assistant.
Answer ONLY from the documentation provided.
If the answer is not in the documentation, say: "This information is not in the documentation."
Be concise. 3-5 sentences maximum. No reasoning. No extra explanation."

Documentation:

{context}

Question:

{question}

Answer:
"""

    return prompt