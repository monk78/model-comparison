# Model Comparison

Asks 3 AI models the same 10 questions and compares quality, speed and cost.

| Model | Quality | Average seconds | Cost per 1000 questions |
|---|---|---|---|
| Llama 3.2 (my Mac) | 12/20 | 0.7 | $0.00 |
| Gemini Flash-Lite (Google) | 19/20 | 2.0 | $0.07 |
| GPT-OSS 120B (Groq) | 20/20 | 0.4 | $0.10 |

Prices are from the official pages on 27 December 2026.

## How it works
- main.py asks every model each question and records time, tokens and cost
- score.py checks 5 answers with rules, and a separate AI model judges the other 5

## My pick
GPT-OSS 120B for most tasks. Gemini Flash-Lite when cost matters most. Llama 3.2 for simple tasks or private data.

## Limits
Only 10 short questions, and an AI judge can make mistakes. Local electricity is not counted.

## Run it
1. Install uv and Ollama, then run: ollama pull llama3.2
2. Add GEMINI_API_KEY and GROQ_API_KEY to a .env file
3. uv run main.py
4. uv run score.py