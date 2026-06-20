import requests

OLLAMA_URL="http://localhost:11434/api/generate"
MODEL_NAME="qwen3:1.7b"

def generate_response(prompt):
    payload={
        "model":MODEL_NAME,
        "prompt":prompt,
        "stream":False,
        "options":{"num_predict":1000}
    }

    response=requests.post(OLLAMA_URL,json=payload)
    response.raise_for_status()
    # print(response.json())
    return response.json()["response"]
