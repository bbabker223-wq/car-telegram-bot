import sqlite3

conn = sqlite3.connect("cars.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS cars (
    plate TEXT PRIMARY KEY,
    location TEXT,
    photo_id TEXT
)
""")

conn.commit()
conn.close()

print("تم إنشاء قاعدة البيانات")