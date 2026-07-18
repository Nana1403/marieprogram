## 🖥️  MARIE Visual Tutor

MARIE Visual Tutor is a beginner-friendly Python desktop app for learning the
basics of MARIE Assembly. Students can write simple MARIE code, assemble it,
run it one instruction at a time, and watch the Program Counter, Instruction
Register, Accumulator, memory, and output change visually.

## Features

- MARIE code editor with a starter program
- Mini assembler for `LOAD`, `STORE`, `ADD`, `SUBT`, `INPUT`, `OUTPUT`, `HALT`, `DEC`, and `HEX`
- Step-by-step simulator
- Visual register boxes and memory table
- Highlighting for changed registers and memory cells
- Simple error messages for unknown instructions, missing variables, missing operands, and missing `HALT`
- Ask MARIE AI helper with an offline fallback

## Example MARIE Program

```text
LOAD X
ADD Y
STORE Z
OUTPUT
HALT

X, DEC 5
Y, DEC 10
Z, DEC 0
```

This program loads `X` into the Accumulator, adds `Y`, stores the result in
`Z`, outputs the answer, and stops.

## Demo Walkthrough

<img src="images/demo.gif" width=500>

## Setup

Create and activate a virtual environment:

    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

Install dependencies:

    ```bash
    pip install -r requirements.txt
    ```

Run the app:

    ```bash
    python main.py
    ```

## Optional AI Setup

Ask MARIE works offline with simple built-in hints. For full AI answers, create a `.env` file:

    ```text
    OPENAI_API_KEY=your_api_key_here
    OPENAI_MODEL=gpt-4o-mini
    ```
