from fastapi import FastAPI
from pydantic import BaseModel
import requests
import re

app = FastAPI()


class Question(BaseModel):
    question: str
    data: list


@app.get("/")
def home():
    return {
        "status": "Running",
        "message": "Power BI AI Assistant"
    }


@app.post("/ask")
def ask_ai(data: Question):

    dashboard = data.data
    question = data.question.lower()

    # --------------------------------
    # 1. Highest Total Amount
    # --------------------------------
    if (
        "highest total amount" in question
        or "maximum total amount" in question
    ):

        record = max(
            dashboard,
            key=lambda x: float(x.get("Total Amount", 0))
        )

        amount = float(record.get("Total Amount", 0))
        gl = record.get("GL Description", "N/A")
        count = record.get("Transaction Count", "N/A")

        return {
            "question": data.question,
            "answer": (
                f"The highest total amount is {amount:,.2f}. "
                f"It belongs to '{gl}'."
            ),
            "calculated_gl": gl,
            "calculated_amount": amount,
            "transaction_count": count
        }


    # --------------------------------
    # 2. Lowest Total Amount
    # --------------------------------
    if (
        "lowest total amount" in question
        or "minimum total amount" in question
    ):

        record = min(
            dashboard,
            key=lambda x: float(x.get("Total Amount", 0))
        )

        amount = float(record.get("Total Amount", 0))
        gl = record.get("GL Description", "N/A")
        count = record.get("Transaction Count", "N/A")

        return {
            "question": data.question,
            "answer": (
                f"The lowest total amount is {amount:,.2f}. "
                f"It belongs to '{gl}'."
            ),
            "calculated_gl": gl,
            "calculated_amount": amount,
            "transaction_count": count
        }


    # --------------------------------
    # 3. Highest Transaction Count
    # --------------------------------
    if (
        "highest transaction count" in question
        or "maximum transaction count" in question
    ):

        record = max(
            dashboard,
            key=lambda x: int(x.get("Transaction Count", 0))
        )

        count = int(record.get("Transaction Count", 0))
        gl = record.get("GL Description", "N/A")
        amount = float(record.get("Total Amount", 0))

        return {
            "question": data.question,
            "answer": (
                f"The highest transaction count is {count}. "
                f"It belongs to '{gl}'."
            ),
            "calculated_gl": gl,
            "calculated_amount": amount,
            "transaction_count": count
        }


    # --------------------------------
    # 4. Total Amount
    # --------------------------------
    if (
        "total amount" in question
        and (
            "what is the total" in question
            or "sum of total amount" in question
        )
    ):

        total = sum(
            float(x.get("Total Amount", 0))
            for x in dashboard
        )

        return {
            "question": data.question,
            "answer": (
                f"The total amount across the provided GL descriptions "
                f"is {total:,.2f}."
            ),
            "total_amount": total
        }


    # --------------------------------
    # 5. Top N by Total Amount
    # --------------------------------
    if "top" in question and "total amount" in question:

        match = re.search(r"top\s+(\d+)", question)

        if match:
            n = int(match.group(1))
        else:
            n = 5

        top_records = sorted(
            dashboard,
            key=lambda x: float(x.get("Total Amount", 0)),
            reverse=True
        )[:n]

        results = []

        for i, record in enumerate(top_records, start=1):

            results.append({
                "rank": i,
                "gl_description": record.get(
                    "GL Description",
                    "N/A"
                ),
                "total_amount": float(
                    record.get("Total Amount", 0)
                ),
                "transaction_count": record.get(
                    "Transaction Count",
                    "N/A"
                )
            })

        return {
            "question": data.question,
            "answer": results
        }


    # --------------------------------
    # 6. Top N by Transaction Count
    # --------------------------------
    if "top" in question and "transaction count" in question:

        match = re.search(r"top\s+(\d+)", question)

        if match:
            n = int(match.group(1))
        else:
            n = 5

        top_records = sorted(
            dashboard,
            key=lambda x: int(x.get("Transaction Count", 0)),
            reverse=True
        )[:n]

        results = []

        for i, record in enumerate(top_records, start=1):

            results.append({
                "rank": i,
                "gl_description": record.get(
                    "GL Description",
                    "N/A"
                ),
                "transaction_count": int(
                    record.get("Transaction Count", 0)
                ),
                "total_amount": float(
                    record.get("Total Amount", 0)
                )
            })

        return {
            "question": data.question,
            "answer": results
        }


    # --------------------------------
    # 7. General Questions → Ollama
    # --------------------------------

    prompt = f"""
You are a Power BI business data assistant.

Use ONLY the dashboard data provided below.

Do not invent values.
Do not change numerical values.
Do not make assumptions.

Dashboard Data:
{dashboard}

User Question:
{data.question}

Give a concise and accurate business answer.
"""

    response = requests.post(
        "http://127.0.0.1:11434/api/generate",
        json={
            "model": "phi3:mini",
            "prompt": prompt,
            "stream": False
        },
        timeout=300
    )

    result = response.json()

    return {
        "question": data.question,
        "answer": result.get(
            "response",
            "No response"
        )
    }