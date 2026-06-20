def build_prompt(question, sections):

    context_parts = []
    for section in sections:
        context_parts.append(
            f""" 
            Section:{section['section_title']}
            Parent Section: {section['parent_section']}
            Content:{section['content']}
""")
        


    context = "\n\n".join(context_parts)

    prompt = f"""/no_think
<|system|>
You are Invoice Circle Documentation Assistant.
You are answering to a user of invoioce circle so respond accordingly,
Answer ONLY using documentation context provided.
Be concise. No reasoning. No extra explanation."
Rules:
- No chain of thought.

Documentation:

{context}

Question:

{question}

Answer:
"""

    return prompt