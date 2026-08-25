import requests

response = requests.post(
    "http://127.0.0.1:8000/ask",
    json={
        "question": "What is Power BI?"
    }
)

print("Status Code:", response.status_code)
print("Response:")
print(response.text)