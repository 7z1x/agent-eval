"""Step 3: send the report to the chatbot webhook."""

import json
import sys
import urllib.error
import urllib.request

from agent_eval import config, files


def build_request(report: list[dict], secret: str) -> urllib.request.Request:
    return urllib.request.Request(
        config.WEBHOOK_URL,
        data=json.dumps({"results": report}).encode("utf-8"),
        headers={"Content-Type": "application/json", "X-Webhook-Secret": secret},
        method="POST",
    )


def main() -> None:
    request = build_request(files.read_json(config.REPORT_FILE), config.env("WEBHOOK_SECRET"))
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            print("Sent:", response.read().decode())
    except urllib.error.HTTPError as error:
        sys.exit(f"Rejected: {error.code} {error.read().decode()}")
    except urllib.error.URLError as error:
        sys.exit(f"Cannot reach the chatbot server: {error.reason}")


if __name__ == "__main__":
    main()
