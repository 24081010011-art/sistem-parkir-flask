from database.db import get_connection

conn = get_connection()
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM slot_parkir")

hasil = cursor.fetchone()

print("Jumlah slot:", hasil[0])

conn.close()