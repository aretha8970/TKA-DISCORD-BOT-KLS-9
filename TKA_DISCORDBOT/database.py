import sqlite3

with sqlite3.connect("tka.db") as con:
    con.execute("""CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL,
        question TEXT NOT NULL, option_a TEXT NOT NULL, option_b TEXT NOT NULL,
        option_c TEXT NOT NULL, option_d TEXT NOT NULL, answer TEXT NOT NULL,
        explanation TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS materials (
        id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT NOT NULL,
        title TEXT NOT NULL, content TEXT NOT NULL)""")
    con.execute("""CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL,
        subject TEXT NOT NULL, is_correct INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

    if con.execute("SELECT COUNT(*) FROM questions").fetchone()[0] == 0:
        con.executemany("""INSERT INTO questions
        (subject,question,option_a,option_b,option_c,option_d,answer,explanation)
        VALUES(?,?,?,?,?,?,?,?)""", [
            ("matematika","Hasil 15 + 27 adalah ...","32","42","47","52","B","15 + 27 = 42."),
            ("matematika","Jika 3x = 21, nilai x adalah ...","6","7","8","9","B","x = 21 dibagi 3 = 7."),
            ("bahasa_indonesia","Gagasan utama paragraf disebut ...","Kalimat penjelas","Ide pokok","Kesimpulan","Judul","B","Ide pokok adalah gagasan utama paragraf."),
            ("bahasa_indonesia","Teks berisi langkah melakukan sesuatu disebut ...","Deskripsi","Narasi","Prosedur","Eksposisi","C","Teks prosedur berisi langkah-langkah.")
        ])

    if con.execute("SELECT COUNT(*) FROM materials").fetchone()[0] == 0:
        con.executemany("INSERT INTO materials(subject,title,content) VALUES(?,?,?)", [
            ("matematika","Operasi Bilangan","Operasi bilangan meliputi penjumlahan, pengurangan, perkalian, dan pembagian."),
            ("matematika","Persamaan Linear","Persamaan linear satu variabel memiliki satu variabel berpangkat satu. Contoh: 3x = 21, maka x = 7."),
            ("bahasa_indonesia","Ide Pokok","Ide pokok adalah inti pembahasan dalam paragraf. Baca seluruh paragraf untuk menemukan gagasan utamanya."),
            ("bahasa_indonesia","Teks Prosedur","Teks prosedur menjelaskan cara melakukan sesuatu melalui tujuan dan langkah-langkah.")
        ])

print("Database tka.db berhasil dibuat.")
