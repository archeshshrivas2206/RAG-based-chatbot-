from search import ImprovedSearch
from ollama_client import generate_response
from prompt_builder import build_prompt

searcher=ImprovedSearch()

def chatbot(query):
    
    documents=searcher.search(query,top_k=1)

    if not documents:
        return ("I could not find this information in the Invoice Circle documentation.",[]) 
    
    prompt=build_prompt(query,documents)
    

    print("Prompt Length:", len(prompt))
    
    print("\n Source :\n")

    for doc in documents:
        print(doc["title"])
    answer=generate_response(prompt)

    return answer