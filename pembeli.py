import json
import uuid

from websockets.sync.client import connect

ALAMAT = "ws://127.0.0.1:8000/ws"
PERTANYAAN = ["hoodie berapaan", "ukuran M ada?"]

session_id = str(uuid.uuid4())
percakapan = []

with connect(ALAMAT) as ws:
    for tanya in PERTANYAAN:
        ws.send(json.dumps({"pesan": tanya, "session_id": session_id}))
        balasan = json.loads(ws.recv(timeout=90))
        jawaban = balasan.get("jawaban") or "ERROR: " + str(balasan.get("error"))
        print("Pembeli:", tanya)
        print("Bot:", jawaban)
        percakapan.append({"pertanyaan": tanya, "jawaban": jawaban})

with open("percakapan.json", "w", encoding="utf-8") as f:
    json.dump(percakapan, f, ensure_ascii=False, indent=2)

print("Tersimpan di percapakan.json")