"""Step 2: Gemini scores every chatbot answer."""

from functools import lru_cache
from typing import Literal

from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

from agent_eval import config, files

Verdict = Literal["pass", "fail", "unknown"]

PROMPT = """You evaluate the answers of a clothing store chatbot. Score ONLY the last answer.
Give each criterion pass, fail, or unknown.
unknown = not enough information to judge.

CRITERIA:
- accurate: pass if every store fact matches the NOTES. fail if even one fact is wrong or made up.
- relevant: pass if it answers what was asked, taking the previous chat into account.
- helpful: pass if the customer knows the next step or gets the information they need.
- tone: pass if friendly, polite and natural. fail if rude or pushy. Also fail if there IS a
  PREVIOUS CHAT but the ANSWER starts with a greeting again (Hello, Hi, Halo, Hai).

Honestly saying "I don't know yet" when the NOTES lack the information counts as accurate.

NOTES:
{notes}

PREVIOUS CHAT:
{history}

QUESTION: {question}
ANSWER: {answer}"""


class Criterion(BaseModel):
    reason: str = Field(description="Short reason, written before the verdict")
    verdict: Verdict


class Scores(BaseModel):
    accurate: Criterion
    relevant: Criterion
    helpful: Criterion
    tone: Criterion


@lru_cache
def model():
    llm = ChatGoogleGenerativeAI(
        model=config.JUDGE_MODEL,
        google_api_key=config.env("GEMINI_API_KEY"),
        timeout=60,
        max_retries=2,
    )
    return llm.with_structured_output(Scores)


def score(question: str, answer: str, history: str = "") -> dict:
    prompt = PROMPT.format(
        notes=config.KNOWLEDGE_FILE.read_text(encoding="utf-8"),
        history=history or "(none)",
        question=question,
        answer=answer,
    )
    return model().invoke(prompt).model_dump()


def evaluate(conversation: list[dict]) -> list[dict]:
    report = []
    history = ""
    for turn in conversation:
        question, answer = turn["question"], turn["answer"]
        item = {"question": question, "answer": answer}
        try:
            if answer.startswith("ERROR:"):
                raise ValueError("the chatbot failed to answer")
            item["scores"] = score(question, answer, history)
        except Exception as error:  # a failed evaluation is recorded as an error
            item["error"] = str(error)
        report.append(item)
        history += f"Customer: {question}\nAssistant: {answer}\n"
    return report


def main() -> None:
    report = evaluate(files.read_json(config.CONVERSATION_FILE))
    for item in report:
        print("\nQuestion:", item["question"])
        if "error" in item:
            print("  ERROR:", item["error"])
        else:
            for name, c in item["scores"].items():
                print(f"  {name:9}: {c['verdict']:7} | {c['reason']}")

    files.write_json(config.REPORT_FILE, report)
    print("\nSaved to", config.REPORT_FILE)


if __name__ == "__main__":
    main()
