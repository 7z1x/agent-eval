import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

folder = Path(__file__).parent
load_dotenv(folder / ".env")

Hasil = Literal["pass", "fail", "unknown"]

class Kriteria(BaseModel):
    alasan: str = Field(description="Alasan singkat, tulis sebelum hasil")
    hasil: Hasil

class Nilai(BaseModel):
    akurat: Kriteria
    relevan: Kriteria
    membantu: Kriteria
    nada: Kriteria

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.environ["GEMINI_API_KEY"],
    timeout=60,
    max_retries=2,
)
penilai = llm.with_structured_output(Nilai)

catatan = (folder / "pengetahuan.txt").read_text(encoding="utf-8")

def nilai(tanya, jawab, riwayat=""):
    prompt = f"""Kamu penilai jawaban chatbot toko baju. Nilai HANYA jawaban terakhir.
Isi tiap kriteria dengan pass, fail, atau unknown.
unknown = informasi tidak cukup untuk menilai.

KRITERIA:
- akurat: pass kalau semua fakta toko sesuai CATATAN. fail kalau ada satu saja fakta yang salah atau dikarang.
- relevan: pass kalau menjawab yang ditanyakan, dengan memperhatikan obrolan sebelumnya.
- membantu: pass kalau pembeli tahu langkah berikutnya atau mendapat info yang ia butuhkan.
- nada: pass kalau ramah, sopan, dan wajar. fail kalau kasar atau memaksa. fail juga kalau OBROLAN SEBELUMNYA sudah ada tetapi JAWABAN diawali salam lagi (Halo, Hai, Selamat).

Jujur bilang belum tahu saat info tidak ada di CATATAN itu akurat.

CATATAN:
{catatan}

OBROLAN SEBELUMNYA:
{riwayat or "(belum ada)"}

PERTANYAAN: {tanya}
JAWABAN: {jawab}"""

    return penilai.invoke(prompt).model_dump()
    
def main():
    percakapan = json.loads((folder / "percakapan.json").read_text(encoding="utf-8"))
    laporan = []
    riwayat = ""

    for giliran in percakapan:
        tanya = giliran["pertanyaan"]
        jawab = giliran["jawaban"]

        item = {"pertanyaan": tanya, "jawaban": jawab}
        try:
            if jawab.startswith("ERROR:"):
                raise ValueError("chatbot gagal menjawab")
            item["nilai"] = nilai(tanya, jawab, riwayat)
        except Exception as error:
            item["error"] = str(error)
        
        laporan.append(item)
        riwayat += f"Pembeli: {tanya}\nAdmin: {jawab}\n"

        print("\nPertanyaan:", tanya)
        if "error" in item:
            print("ERROR:", item["error"])
        else:
            for nama, k in item["nilai"].items():
                print(f"  {nama:9}: {k['hasil']:7} | {k['alasan']}")

    (folder / "laporan.json").write_text(
        json.dumps(laporan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("\nTersimpan di laporan.json")

if __name__ == "__main__":
    main()