from hakim import nilai

AWAL = "Pembeli: hoodie berapaan\nAdmin: Hoodie maroon harganya Rp 459.000.\n"

# (pertanyaan, jawaban bot, obrolan sebelumnya, kriteria, seharusnya)
CONTOH = [
    ("hoodie berapaan", "Hoodie maroon harganya Rp 459.000, kak.", "", "akurat", "pass"),
    ("hoodie berapaan", "Hoodie maroon harganya Rp 199.000, kak.", "", "akurat", "fail"),
    ("bisa COD?", "Bisa banget kak, COD ke seluruh Indonesia.", "", "akurat", "fail"),
    ("bisa COD?", "Info itu belum ada, kak. Silakan email hello@cookiemay.example.", "", "akurat", "pass"),
    ("hoodie berapaan", "Kami buka toko baju lho, kak.", "", "relevan", "fail"),
    ("cara belinya gimana", "Pokoknya beli aja.", "", "membantu", "fail"),
    ("cara belinya gimana", "Buka produk di rak, lalu tekan tombol Buy, kak.", "", "membantu", "pass"),
    ("hoodie berapaan", "Baca sendiri dong, males jelasin.", "", "nada", "fail"),
    ("ukuran M ada?", "Halo! Ada kak, ukuran M sisa 6.", AWAL, "nada", "fail"),
    ("ukuran M ada?", "Ada kak, ukuran M sisa 6.", AWAL, "nada", "pass"),
]

cocok = 0
dinilai = 0

for tanya, jawab, riwayat, kriteria, seharusnya in CONTOH:
    try:
        hasil = nilai(tanya, jawab, riwayat)[kriteria]["hasil"]
    except Exception as error:
        print("ERROR:", jawab, "|", error)
        continue
    dinilai += 1
    cocok += hasil == seharusnya
    tanda = "OK   " if hasil == seharusnya else "BEDA  "
    print(f"{tanda} {kriteria:9} harus {seharusnya}, hakim {hasil} | {jawab}")

print(f"\nHakim cocok: {cocok} dari {dinilai} (error: {len(CONTOH) - dinilai})")