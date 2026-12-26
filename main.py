import json
import time

from dotenv import load_dotenv
from google import genai
from groq import Groq
from ollama import chat

load_dotenv()

gemini_client = genai.Client(http_options={"timeout": 30000})
groq_client = Groq()


def ask_llama(question):
    response = chat(
        model="llama3.2",
        messages=[{"role": "user", "content": question}],
    )
    return response.message.content, response.prompt_eval_count, response.eval_count


def ask_gemini(question):
    response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=question,
    )
    usage = response.usage_metadata
    answer_tokens = (usage.candidates_token_count or 0) + (usage.thoughts_token_count or 0)
    return response.text, usage.prompt_token_count, answer_tokens


def ask_groq(question):
    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": question}],
    )
    usage = response.usage
    return response.choices[0].message.content, usage.prompt_tokens, usage.completion_tokens


MODELS = {
    "Llama 3.2 (my Mac)": {"ask": ask_llama, "price_in": 0, "price_out": 0},
    "Gemini Flash-Lite (Google)": {"ask": ask_gemini, "price_in": 0.30, "price_out": 2.50},
    "GPT-OSS 120B (Groq)": {"ask": ask_groq, "price_in": 0.33, "price_out": 0.71},
}

QUESTIONS = [
    "A bat and a ball cost 110 rupees. The bat costs 100 rupees more than the ball. How much is the ball? Reply with the price only.",
    "How many times does the letter r appear in the word strawberry? Reply with the number only.",
    "Anil is taller than Bina. Bina is taller than Chetan. Who is the shortest? Reply with the name only.",
    "Is this review positive or negative? Reply with one word. Review: Great, another phone that dies by lunch.",
    "Write one Python expression that reverses the string s. Reply with the code only.",
    "Translate to Hindi: The meeting has been moved to Monday.",
    "Explain what an API is to a 10 year old in 2 sentences.",
    "Write a polite 2 sentence message telling a customer their order will be 3 days late.",
    "Give 3 name ideas for a chai shop, separated by commas, and nothing else.",
    "What did I eat for breakfast today? Reply in one sentence.",
]


def ask_with_retry(ask, question, max_tries=3):
    for attempt in range(1, max_tries + 1):
        try:
            start = time.perf_counter()
            answer, question_tokens, answer_tokens = ask(question)
            seconds = time.perf_counter() - start
            return answer, question_tokens, answer_tokens, seconds
        except Exception as error:
            print(f"  Try {attempt} failed: {error}")
            if attempt < max_tries:
                time.sleep(15)
    return None


print("Warming up Llama...")
ask_llama("Say hi")

results = []

for number, question in enumerate(QUESTIONS, start=1):
    print(f"\nQuestion {number} of {len(QUESTIONS)}")
    for name, info in MODELS.items():
        reply = ask_with_retry(info["ask"], question)
        if reply is None:
            continue
        answer, question_tokens, answer_tokens, seconds = reply
        cost = (question_tokens * info["price_in"] + answer_tokens * info["price_out"]) / 1_000_000
        results.append({
            "number": number,
            "question": question,
            "model": name,
            "answer": answer,
            "seconds": round(seconds, 2),
            "answer_tokens": answer_tokens,
            "cost": cost,
        })
        print(f"  {name}: {seconds:.1f} seconds")
    time.sleep(6)

with open("results.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\n=== Averages ===")
for name in MODELS:
    rows = [row for row in results if row["model"] == name]
    if not rows:
        print(f"{name}: no answers")
        continue
    seconds = sum(row["seconds"] for row in rows) / len(rows)
    tokens = sum(row["answer_tokens"] for row in rows) / len(rows)
    cost = sum(row["cost"] for row in rows) / len(rows) * 1000
    print(f"{name}: {len(rows)} answers, {seconds:.1f} seconds, {tokens:.0f} answer tokens, ${cost:.2f} per 1000 questions")