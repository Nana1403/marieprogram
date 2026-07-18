from __future__ import annotations

import os

from dotenv import load_dotenv


SYSTEM_PROMPT = """
You are Ask MARIE, a friendly tutor for beginners learning the MARIE computer
architecture. Explain MARIE Assembly, registers, memory, and simple errors in
plain language. Keep answers short, encouraging, and concrete.
""".strip()


def ask_marie(question: str, code: str = "", state_summary: str = "") -> str:
    if not question.strip():
        return "Ask a question like: What does LOAD X do?"

    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _offline_answer(question)

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Question: {question}\n\n"
                        f"Current code:\n{code}\n\n"
                        f"Current machine state:\n{state_summary}"
                    ),
                },
            ],
            temperature=0.2,
            max_tokens=250,
        )
        return response.choices[0].message.content or "I could not generate an answer."
    except Exception as exc:
        return f"Ask MARIE could not reach the AI service. Offline hint: {_offline_answer(question)}\n\nDetails: {exc}"


def _offline_answer(question: str) -> str:
    upper = question.upper()
    if "LOAD" in upper:
        return "LOAD X copies the value stored at label X into the Accumulator (AC)."
    if "STORE" in upper:
        return "STORE X copies the current Accumulator value into memory at label X."
    if "ADD" in upper:
        return "ADD X adds the value at label X to the Accumulator."
    if "SUBT" in upper or "SUBTRACT" in upper:
        return "SUBT X subtracts the value at label X from the Accumulator."
    if "AC" in upper or "ACCUMULATOR" in upper:
        return "The Accumulator is the main working register. Most math changes the AC."
    if "PC" in upper or "PROGRAM COUNTER" in upper:
        return "The Program Counter stores the address of the next instruction to run."
    return (
        "Set OPENAI_API_KEY in a .env file to enable full AI answers. "
        "For now, remember: PC chooses the next instruction, IR shows the current "
        "instruction, AC stores working values, and memory stores data."
    )
