"""Step 1: ask the chatbot over WebSocket and save the conversation."""

import json
import sys
import uuid

from websockets.sync.client import connect

from agent_eval import config, files


def chat(ws, questions: list[str], session_id: str) -> list[dict]:
    conversation = []
    for question in questions:
        ws.send(json.dumps({"message": question, "session_id": session_id}))
        response = json.loads(ws.recv(timeout=90))
        answer = response.get("answer") or "ERROR: " + str(response.get("error"))
        print("Buyer:", question)
        print("Bot  :", answer)
        conversation.append({"question": question, "answer": answer})
    return conversation


def main() -> None:
    questions = files.read_json(config.SCENARIOS_FILE)
    try:
        with connect(config.WS_URL) as ws:
            conversation = chat(ws, questions, str(uuid.uuid4()))
    except OSError as error:
        sys.exit(f"Cannot reach the chatbot: {error}")

    files.write_json(config.CONVERSATION_FILE, conversation)
    print("Saved to", config.CONVERSATION_FILE)


if __name__ == "__main__":
    main()
