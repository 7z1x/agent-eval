import json
import os
import urllib.error
import urllib.request
from pathlib import Path

from dotenv import load_dotenv

folder = Path(__file__).parent
load_dotenv(folder / ".env")

ALAMAT = "http://127.0.0.1:8000/webhook/penilaian"

laporan = json.loads((folder / "laporan.json").read_text(encoding="utf-8"))

surat = urllib.request.Request(
    ALAMAT,
    data=json.dumps({"hasil": laporan}).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "X-Webhook-Secret": os.environ["WEBHOOK_SECRET"],
    },
    method="POST",
)

try:
    with urllib.request.urlopen(surat, timeout=15) as balasan:
        print("Terkirim:", balasan.read().decode())
except urllib.error.HTTPError as error:
    print("Ditolak:", error.code, error.read().decode())
except urllib.error.URLError as error:
    print("Server chatbot tidak bisa dihubungi:", error.reason)