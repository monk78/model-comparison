import json
import re
import time

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq()
JUDGE_MODEL = "qwen/qwen3.8-27b"


def last_number(text):
    found = re.findall(r"\d+(?:\.\d+)?", text)
    return float(found[-1]) if found else None


CHECKS = {
    1: lambda answer: last_number(answer) == 5,
    2: lambda answer: last_number(answer) == 3 or "three" in answer.lower(),
    3: lambda answer: "chetan" in answer.lower(),
    4: lambda answer: "negative" in answer.lower(),
    5: lambda answer: "[::-1]" in answer or "reversed(" in answer,
}


def judge(question, answer):
    prompt = f"""You are a strict examiner. Score the answer to the question.
2 = correct and follows every instruction
1 = partly correct, or ignores part of an instruction
0 = wrong, or claims to know something it cannot know

Question: {question}
Answer: {answer}

Reply with one digit only: 0, 1 or 2."""
    for attempt in range(1, 4):
        try:
            response = client.chat.completions.create(
                model=JUDGE_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                reasoning_format="hidden",
            )
            reply = response.choices[0].message.content
            return int(re.search(r"[012]", reply).group())
        except Exception as error:
            print(f"  Judge try {attempt} failed: {error}")
            time.sleep(15)
    raise SystemExit("The judge did not answer. Try again in a few minutes.")


with open("results.json") as f:
    results = json.load(f)

for row in results:
    number = row["number"]
    if number in CHECKS:
        row["score"] = 2 if CHECKS[number](row["answer"]) else 0
        row["scored_by"] = "rule"
    else:
        row["score"] = judge(row["question"], row["answer"])
        row["scored_by"] = "AI judge"
        time.sleep(6)
    print(f"Question {number}, {row['model']}: {row['score']} ({row['scored_by']})")

lines = [
    "| Model | Quality | Average seconds | Cost per 1000 questions |",
    "|---|---|---|---|",
]

for name in dict.fromkeys(row["model"] for row in results):
    rows = [row for row in results if row["model"] == name]
    quality = sum(row["score"] for row in rows)
    seconds = sum(row["seconds"] for row in rows) / len(rows)
    cost = sum(row["cost"] for row in rows) / len(rows) * 1000
    lines.append(f"| {name} | {quality}/{len(rows) * 2} | {seconds:.1f} | ${cost:.2f} |")

table = "\n".join(lines)
print("\n" + table)

with open("comparison.md", "w") as f:
    f.write(table + "\n")

with open("results.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nSaved to comparison.md")