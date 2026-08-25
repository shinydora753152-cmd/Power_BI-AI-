import requests

response = requests.post(
    "http://127.0.0.1:11434/api/generate",
    json={
        "model": "llama3:latest",
        "prompt": "Hello",
        "stream": False
    },
    timeout=300
)

print(response.status_code)
print(response.json())