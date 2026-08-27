from src.llm import ask_llm


def main():
    prompt = """
You are an AI recruitment assistant.

A Data Analyst position requires:
- Python
- SQL
- Microsoft Excel
- Power BI
- Data analysis
- Data visualization

Explain in exactly 5 concise bullet points what makes a candidate
suitable for this position.
"""

    result = ask_llm(prompt)

    print("\n" + "=" * 70)
    print("QWEN3 RECRUITMENT ASSISTANT TEST")
    print("=" * 70)
    print(result)
    print("=" * 70)


if __name__ == "__main__":
    main()
