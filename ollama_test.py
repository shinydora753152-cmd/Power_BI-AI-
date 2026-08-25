from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

app = FastAPI()

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask_ai(data: Question):

    url = "http://127.0.0.1:11434/api/generate"

    payload = {
        "model": "llama3:latest",
        "prompt": data.question,
        "stream": False,
        "options": {
            "num_predict": 100
        }
    }

    print("Sending request to Ollama...")

    try:
        response = requests.post(
            url,
            json=payload,
            timeout=300
        )

        response.raise_for_status()

        result = response.json()

        return {
            "question": data.question,
            "answer": result["response"]
        }

    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="Ollama took too long to respond."
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )