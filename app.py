from flask import Flask, render_template, request
from database.db import get_connection
from datetime import datetime
from flask import Flask, render_template, request, redirect, session

app = Flask(__name__)

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id_user,
                nama,
                role
            FROM users
            WHERE username=%s
            AND password=%s
        """, (
            username,
            password
        ))

        user = cursor.fetchone()

        conn.close()

        if user:

            session['user'] = user[1]
            session['role'] = user[2]

            return redirect('/')

        return """
        <h3 style='color:red'>
        Login gagal!
        </h3>
        """

    return render_template('login.html')

app.secret_key = 'parkir123'

@app.route('/')
def home():

    conn = get_connection()
    cursor = conn.cursor()

    # total slot
    cursor.execute("""
        SELECT COUNT(*)
        FROM slot_parkir
    """)
    total_slot = cursor.fetchone()[0]

    # kosong
    cursor.execute("""
        SELECT COUNT(*)
        FROM slot_parkir
        WHERE status='Kosong'
    """)
    slot_kosong = cursor.fetchone()[0]

    # terisi
    cursor.execute("""
        SELECT COUNT(*)
        FROM slot_parkir
        WHERE status='Terisi'
    """)
    slot_terisi = cursor.fetchone()[0]

    # pendapatan
    cursor.execute("""
        SELECT IFNULL(SUM(total_bayar),0)
        FROM pembayaran
        WHERE status='Lunas'
    """)
    pendapatan = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'index.html',
        total_slot=total_slot,
        slot_kosong=slot_kosong,
        slot_terisi=slot_terisi,
        pendapatan=pendapatan
    )

@app.route('/slot')
def slot():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM slot_parkir
        ORDER BY id_slot
    """)

    slots = cursor.fetchall()

    conn.close()

    total_slot = len(slots)

    slot_kosong = len(
        [slot for slot in slots if slot[2] == 'Kosong']
    )

    slot_terisi = len(
        [slot for slot in slots if slot[2] == 'Terisi']
    )

    return render_template(
        'slot.html',
        slots=slots,
        total_slot=total_slot,
        slot_kosong=slot_kosong,
        slot_terisi=slot_terisi
    )

@app.route('/masuk', methods=['GET', 'POST'])
def masuk():

    if request.method == 'POST':

        plat_nomor = request.form['plat_nomor']
        jenis = request.form['jenis_kendaraan']

        conn = get_connection()
        cursor = conn.cursor()

        #validasi kendaraan masih di parkir atau tidak
        cursor.execute("""
            SELECT t.id_tiket
            FROM tiket_parkir t
            JOIN kendaraan k
            ON t.id_kendaraan = k.id_kendaraan
            WHERE k.plat_nomor=%s
            AND t.status='Aktif'
        """, (plat_nomor,))

        cek = cursor.fetchone()

        if cek:
            conn.close()
            return """
            <h3 style='color:red'>
            Kendaraan masih berada di area parkir!
            </h3>
            """

        # cari slot kosong
        cursor.execute("""
            SELECT id_slot
            FROM slot_parkir
            WHERE jenis_kendaraan=%s
            AND status='Kosong'
            LIMIT 1
        """, (jenis,))

        slot = cursor.fetchone()

        if not slot:
            conn.close()
            return "Tidak ada slot kosong!"

        id_slot = slot[0]

        # simpan kendaraan
        cursor.execute("""
            INSERT INTO kendaraan
            (plat_nomor, jenis_kendaraan)
            VALUES (%s,%s)
        """, (plat_nomor, jenis))

        id_kendaraan = cursor.lastrowid

        # generate tiket
        waktu_masuk = datetime.now()

        tiket = (
            "PKR-" +
            waktu_masuk.strftime("%Y%m%d%H%M%S")
        )

        # simpan tiket
        cursor.execute("""
            INSERT INTO tiket_parkir
            (
                id_tiket,
                id_kendaraan,
                id_slot,
                waktu_masuk,
                status
            )
            VALUES
            (%s,%s,%s,%s,'Aktif')
        """, (
            tiket,
            id_kendaraan,
            id_slot,
            waktu_masuk
        ))

        # update slot
        cursor.execute("""
            UPDATE slot_parkir
            SET status='Terisi'
            WHERE id_slot=%s
        """, (id_slot,))

        conn.commit()
        conn.close()

        return render_template(
            'tiket.html',
            tiket=tiket,
            plat=plat_nomor,
            jenis=jenis,
            slot=id_slot,
            waktu_masuk=waktu_masuk.strftime(
                "%d-%m-%Y %H:%M:%S"
            )
        )

    return render_template('masuk.html')

@app.route('/keluar')
def keluar():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            t.id_tiket,
            k.plat_nomor,
            k.jenis_kendaraan,
            t.id_slot,
            t.waktu_masuk
        FROM tiket_parkir t
        JOIN kendaraan k
        ON t.id_kendaraan = k.id_kendaraan
        WHERE t.status='Aktif'
        ORDER BY t.waktu_masuk
    """)

    kendaraan = cursor.fetchall()

    conn.close()

    return render_template(
        'keluar.html',
        kendaraan=kendaraan
    )

@app.route('/proses_keluar/<id_tiket>')
def proses_keluar(id_tiket):

    if 'user' not in session:
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            t.id_tiket,
            k.plat_nomor,
            k.jenis_kendaraan,
            t.id_slot,
            t.waktu_masuk
        FROM tiket_parkir t
        JOIN kendaraan k
        ON t.id_kendaraan = k.id_kendaraan
        WHERE t.id_tiket=%s
    """, (id_tiket,))

    data = cursor.fetchone()

    waktu_masuk = data[4]
    waktu_keluar = datetime.now()

    durasi_jam = max(
        1,
        int(
            (
                waktu_keluar -
                waktu_masuk
            ).total_seconds() / 3600
        )
    )

    if data[2] == "Motor":
        biaya = durasi_jam * 3000
    else:
        biaya = durasi_jam * 5000

    conn.close()

    return render_template(
        'pembayaran.html',
        id_tiket=data[0],
        plat=data[1],
        jenis=data[2],
        slot=data[3],
        durasi=durasi_jam,
        biaya=biaya
    )

@app.route('/bayar', methods=['POST'])
def bayar():

    id_tiket = request.form['id_tiket']
    metode = request.form['metode']
    biaya = request.form['biaya']

    conn = get_connection()
    cursor = conn.cursor()

    # ambil slot dari tiket
    cursor.execute("""
        SELECT id_slot
        FROM tiket_parkir
        WHERE id_tiket=%s
    """, (id_tiket,))

    tiket = cursor.fetchone()

    if not tiket:
        conn.close()
        return "Tiket tidak ditemukan"

    id_slot = tiket[0]

    # simpan pembayaran
    cursor.execute("""
        INSERT INTO pembayaran
        (
            id_tiket,
            metode,
            total_bayar,
            status
        )
        VALUES
        (%s,%s,%s,'Lunas')
    """, (
        id_tiket,
        metode,
        biaya
    ))

    # update tiket
    cursor.execute("""
        UPDATE tiket_parkir
        SET
            status='Selesai',
            waktu_keluar=%s
        WHERE id_tiket=%s
    """, (
        datetime.now(),
        id_tiket
    ))

    # kosongkan slot
    cursor.execute("""
        UPDATE slot_parkir
        SET status='Kosong'
        WHERE id_slot=%s
    """, (
        id_slot,
    ))

    conn.commit()
    conn.close()

    return render_template(
        'bayar_sukses.html',
        metode=metode
    )

@app.route('/laporan')
def laporan():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            p.id_pembayaran,
            k.plat_nomor,
            k.jenis_kendaraan,
            t.id_slot,
            t.waktu_masuk,
            t.waktu_keluar,
            p.metode,
            p.total_bayar
        FROM pembayaran p
        JOIN tiket_parkir t
            ON p.id_tiket = t.id_tiket
        JOIN kendaraan k
            ON t.id_kendaraan = k.id_kendaraan
        ORDER BY p.id_pembayaran DESC
    """)

    laporan = cursor.fetchall()

    conn.close()

    return render_template(
        'laporan.html',
        laporan=laporan
    )

@app.route('/tiket_hilang/<id_tiket>')
def tiket_hilang(id_tiket):

    DENDA = 50000

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id_slot
        FROM tiket_parkir
        WHERE id_tiket=%s
    """, (id_tiket,))

    data = cursor.fetchone()

    if not data:
        conn.close()
        return "Tiket tidak ditemukan"

    id_slot = data[0]

    cursor.execute("""
    INSERT INTO pembayaran
    (
        id_tiket,
        metode,
        total_bayar,
        status
    )
    VALUES
    (%s,'Tiket Hilang',%s,'Lunas')
""", (
    id_tiket,
    DENDA
))

    cursor.execute("""
        UPDATE tiket_parkir
        SET
            status='Selesai',
            waktu_keluar=%s
        WHERE id_tiket=%s
    """, (
        datetime.now(),
        id_tiket
    ))

    cursor.execute("""
        UPDATE slot_parkir
        SET status='Kosong'
        WHERE id_slot=%s
    """, (
        id_slot,
    ))

    conn.commit()
    conn.close()

    return f"""
    <h2>⚠ Tiket Hilang</h2>

    <h3>Denda Rp {DENDA:,}</h3>

    <a href='/keluar'>
        Kembali
    </a>
    """

if __name__ == '__main__':
    app.run(debug=True)