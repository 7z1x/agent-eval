# agent-eval: Chatbot Evaluator (LLM-as-a-judge)

A separate program that acts as a buyer, scores the answers of the
[Cookie May](https://github.com/7z1x/cookie-may) chatbot, and sends the results back.

## Flow

```
buyer   -- WebSocket --> chatbot        results/conversation.json
judge   -- Gemini                       results/report.json
sender  -- webhook   --> chatbot
```

## Structure
| Path | Content |
|---|---|
| `agent_eval/` | buyer, judge, sender, calibrate |
| `data/scenarios.json` | buyer questions |
| `data/golden_examples.json` | labelled examples for testing the judge |
| `data/knowledge.txt` | reference facts (copied from the chatbot) |
| `tests/` | automated tests |

## Criteria (pass / fail / unknown)
| Criterion | Meaning |
|---|---|
| accurate | facts match the store notes |
| relevant | answers what was asked |
| helpful | the buyer is helped or knows the next step |
| tone | friendly and natural, no repeated greeting |

A failed evaluation is recorded as an error and gets no score.

## Getting started
Requires Python 3.13 and the chatbot running at http://127.0.0.1:8000.

```
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Fill in `.env` (`WEBHOOK_SECRET` must match the chatbot), then run in order:

```
.venv\Scripts\python -m agent_eval.buyer
.venv\Scripts\python -m agent_eval.judge
.venv\Scripts\python -m agent_eval.sender
```

## Testing the judge

```
.venv\Scripts\python -m agent_eval.calibrate
```

It compares the judge with 10 labelled examples.

## Tests
No `.env` or external services needed.

```
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m pytest
```

## Limitations
- The judge uses the same model as the chatbot.
- Few and easy labelled examples.
- The buyer scenario is only two fixed questions.
