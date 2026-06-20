from search import ImprovedSearch
from ollama_client import generate_response
from prompt_builder import build_prompt
from section_retriever import get_relevant_sections

searcher=ImprovedSearch()

def chatbot(query):

    file_results = searcher.search(
        query,
        top_k=2
    )
    if not file_results:
        return (
            "I could not find this information in the Invoice Circle documentation.",
            []
        )
    filenames = [
        result["filename"]
        for result in file_results
    ]
    section_results = get_relevant_sections(
        query,
        filenames,
        top_k=3
    )
    print("\nRetrieved Files:\n")
    for file in filenames:
        print(file)

    print("\nRetrieved Sections:\n")

    for section in section_results:
        print(
            f"- {section['section_title']}"
        )
    prompt = build_prompt(
        query,
        section_results
    )
    print(
        "Prompt Length:",
        len(prompt)
    )
    answer = generate_response(
        prompt
    )

    return answer
if __name__ == "__main__":

    response = chatbot(
        "how do i add payment"
    )

    print("\n")
    print(response)