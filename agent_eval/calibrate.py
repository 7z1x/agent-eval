"""Test the judge with examples whose correct verdict is already known."""

from agent_eval import config, files, judge


def main() -> None:
    examples = files.read_json(config.GOLDEN_FILE)
    matched = scored = 0

    for e in examples:
        try:
            scores = judge.score(e["question"], e["answer"], e["history"])
        except Exception as error:
            print("ERROR:", e["answer"], "|", error)
            continue
        verdict = scores[e["criterion"]]["verdict"]
        scored += 1
        matched += verdict == e["expected"]
        mark = "OK  " if verdict == e["expected"] else "DIFF"
        print(
            f"{mark} {e['criterion']:9} expected {e['expected']}, got {verdict} | {e['answer']}"
        )

    print(f"\nJudge matched: {matched} of {scored} (errors: {len(examples) - scored})")


if __name__ == "__main__":
    main()
