# agent-eval: Penilai Chatbot (LLM-as-a-judge)

Program terpisah yang bertindak sebagai pembeli, menilai jawaban chatbot Cookie May, lalu mengirim hasilnya.

## Alur
1. `pembeli.py` bertanya ke chatbot lewat WebSocket, hasil di `percakapan.json`.
2. `hakim.py` menilai tiap jawaban dengan Gemini, hasil di `laporan.json`.
3. `kirim.py` mengirim hasil ke webhook chatbot.

## Kriteria (pass / fail / unknown)
| Kriteria | Arti |
|---|---|
| akurat | fakta sesuai catatan toko |
| relevan | menjawab yang ditanyakan |
| membantu | pembeli terbantu atau tahu langkah berikutnya |
| nada | ramah dan wajar, tanpa salam berulang |

Penilaian yang gagal dicatat sebagai error, tidak diberi nilai.

## Menguji hakim
`uji_hakim.py` berisi 10 contoh berlabel. Hasil terakhir: cocok 10 dari 10.

Pada percobaan awal hakim meloloskan salam berulang; aturannya diperjelas setelah itu. Jadi angka ini bukan ukuran akurasi umum.

## Menjalankan
Chatbot harus menyala di http://127.0.0.1:8000.

```
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Buat file `.env` (`WEBHOOK_SECRET` sama dengan di chatbot):

```
GEMINI_API_KEY=
WEBHOOK_SECRET=
```

```
.venv\Scripts\python pembeli.py
.venv\Scripts\python hakim.py
.venv\Scripts\python kirim.py
```

## Keterbatasan
- Hakim memakai model yang sama dengan chatbot.
- Contoh uji sedikit dan mudah.
- Skenario pembeli masih dua pertanyaan tetap.