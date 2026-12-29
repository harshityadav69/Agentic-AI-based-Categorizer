"""Categorise expenses.csv with a local Ollama model."""

import csv
from collections import defaultdict
from typing import Literal

from pydantic import BaseModel
from pydantic_ai import Agent, NativeOutput
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

MODEL_NAME = "llama3.2:1b"
INPUT_FILE = "expenses.csv"
OUTPUT_FILE = "categorised.csv"


class Expense(BaseModel):
    category: Literal[
        "Food", "Transport", "Bills", "Groceries",
        "Health", "Entertainment", "Shopping", "Other",
    ]


INSTRUCTIONS = """You label one expense with one category.
Examples:
Swiggy or Zomato order -> Food
Uber, Ola, petrol -> Transport
Electricity, broadband, mobile recharge -> Bills
BigBasket, Blinkit -> Groceries
Pharmacy, doctor -> Health
Netflix, movie tickets -> Entertainment
Amazon, Flipkart -> Shopping
If none fit, use Other."""

model = OllamaModel(
    MODEL_NAME,
    provider=OllamaProvider(base_url="http://localhost:11434/v1"),
)

agent = Agent(
    model,
    output_type=NativeOutput(Expense),
    instructions=INSTRUCTIONS,
    model_settings={"temperature": 0},
    retries=2,
)


def categorise(description: str) -> str:
    try:
        return agent.run_sync(description).output.category
    except Exception as error:
        print(f"  Could not label '{description}': {error}")
        return "Unlabelled"


def main() -> None:
    with open(INPUT_FILE, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    totals: defaultdict[str, float] = defaultdict(float)

    for row in rows:
        row["category"] = categorise(row["description"])
        totals[row["category"]] += float(row["amount"])
        print(f"{row['description']:<30} {row['category']}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "description", "amount", "category"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print("\nTotals (Rs)")
    for category, total in sorted(totals.items(), key=lambda item: -item[1]):
        print(f"{category:<15} {total:>10.2f}")


if __name__ == "__main__":
    main()
