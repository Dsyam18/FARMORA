import os
from functools import wraps
from flask import Flask, flash, redirect, render_template, request, session, url_for, abort
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_db, init_app, init_db
from security import login_required, role_required

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
app.config["DATABASE"] = os.environ.get("DATABASE_PATH", "instance/farmora.db")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY belum diatur. Salin .env.example menjadi .env dan isi secret.")
init_app(app)

@app.cli.command("init-db")
def init_db_command():
    """Buat tabel database."""
    init_db()
    print("Database FARMORA berhasil dibuat.")

@app.cli.command("create-admin")
def create_admin_command():
    """Buat admin pertama menggunakan environment ADMIN_USERNAME dan ADMIN_PASSWORD."""
    from werkzeug.security import generate_password_hash
    username = os.environ.get("ADMIN_USERNAME")
    password = os.environ.get("ADMIN_PASSWORD")
    if not username or not password or len(password) < 12:
        raise RuntimeError("Atur ADMIN_USERNAME dan ADMIN_PASSWORD (minimal 12 karakter) di environment.")
    db = get_db()
    existing = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if existing:
        print("Username tersebut sudah ada.")
        return
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
        (username, generate_password_hash(password))
    )
    db.commit()
    print("Akun admin berhasil dibuat.")

@app.route("/")
def home():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            flash("Login berhasil.", "success")
            return redirect(url_for("dashboard"))
        flash("Username atau password salah.", "error")
    return render_template("login.html")

@app.post("/logout")
@login_required
def logout():
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    stats = {
        "ternak": db.execute("SELECT COUNT(*) FROM ternak").fetchone()[0],
        "pakan": db.execute("SELECT COALESCE(SUM(stok_kg), 0) FROM pakan").fetchone()[0],
        "sakit": db.execute("SELECT COUNT(*) FROM kesehatan WHERE status = 'Sakit'").fetchone()[0],
    }
    recent = db.execute(
        "SELECT * FROM ternak ORDER BY id DESC LIMIT 5"
    ).fetchall()
    return render_template("dashboard.html", stats=stats, recent=recent)

@app.route("/ternak")
@login_required
def ternak_index():
    rows = get_db().execute("SELECT * FROM ternak ORDER BY id DESC").fetchall()
    return render_template("ternak/index.html", rows=rows)

@app.route("/ternak/tambah", methods=["GET", "POST"])
@role_required("admin")
def ternak_add():
    if request.method == "POST":
        form = [request.form.get(k, "").strip() for k in ("kode", "jenis", "umur", "jenis_kelamin", "berat", "status")]
        if not form[0] or not form[1]:
            flash("Kode dan jenis ternak wajib diisi.", "error")
        else:
            try:
                get_db().execute(
                    """INSERT INTO ternak (kode, jenis, umur, jenis_kelamin, berat, status)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (form[0], form[1], form[2], form[3], float(form[4] or 0), form[5] or "Sehat")
                )
                get_db().commit()
                flash("Data ternak berhasil ditambahkan.", "success")
                return redirect(url_for("ternak_index"))
            except Exception:
                get_db().rollback()
                flash("Gagal menyimpan. Pastikan kode ternak belum digunakan dan berat berupa angka.", "error")
    return render_template("ternak/form.html", row=None)

@app.route("/ternak/<int:item_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def ternak_edit(item_id):
    db = get_db()
    row = db.execute("SELECT * FROM ternak WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        abort(404)
    if request.method == "POST":
        f = request.form
        try:
            db.execute("""UPDATE ternak SET kode=?, jenis=?, umur=?, jenis_kelamin=?, berat=?, status=?
                          WHERE id=?""",
                       (f["kode"].strip(), f["jenis"].strip(), f.get("umur","").strip(),
                        f.get("jenis_kelamin","").strip(), float(f.get("berat") or 0),
                        f.get("status","Sehat"), item_id))
            db.commit()
            flash("Data ternak diperbarui.", "success")
            return redirect(url_for("ternak_index"))
        except Exception:
            db.rollback()
            flash("Gagal memperbarui data. Periksa kembali input.", "error")
    return render_template("ternak/form.html", row=row)

@app.post("/ternak/<int:item_id>/hapus")
@role_required("admin")
def ternak_delete(item_id):
    db = get_db()
    db.execute("DELETE FROM ternak WHERE id = ?", (item_id,))
    db.commit()
    flash("Data ternak dihapus.", "success")
    return redirect(url_for("ternak_index"))

@app.route("/pakan")
@login_required
def pakan_index():
    rows = get_db().execute("SELECT * FROM pakan ORDER BY id DESC").fetchall()
    return render_template("pakan/index.html", rows=rows)

@app.route("/pakan/tambah", methods=["GET", "POST"])
@role_required("admin")
def pakan_add():
    if request.method == "POST":
        f = request.form
        try:
            get_db().execute("INSERT INTO pakan (nama, stok_kg, keterangan) VALUES (?, ?, ?)",
                             (f["nama"].strip(), float(f.get("stok_kg") or 0), f.get("keterangan","").strip()))
            get_db().commit()
            flash("Data pakan ditambahkan.", "success")
            return redirect(url_for("pakan_index"))
        except Exception:
            get_db().rollback()
            flash("Gagal menyimpan data pakan.", "error")
    return render_template("pakan/form.html", row=None)

@app.route("/pakan/<int:item_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def pakan_edit(item_id):
    db = get_db()
    row = db.execute("SELECT * FROM pakan WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        abort(404)
    if request.method == "POST":
        f = request.form
        try:
            db.execute("UPDATE pakan SET nama=?, stok_kg=?, keterangan=? WHERE id=?",
                       (f["nama"].strip(), float(f.get("stok_kg") or 0), f.get("keterangan","").strip(), item_id))
            db.commit()
            flash("Data pakan diperbarui.", "success")
            return redirect(url_for("pakan_index"))
        except Exception:
            db.rollback()
            flash("Gagal memperbarui data pakan.", "error")
    return render_template("pakan/form.html", row=row)

@app.post("/pakan/<int:item_id>/hapus")
@role_required("admin")
def pakan_delete(item_id):
    db = get_db()
    db.execute("DELETE FROM pakan WHERE id = ?", (item_id,))
    db.commit()
    flash("Data pakan dihapus.", "success")
    return redirect(url_for("pakan_index"))

@app.route("/kesehatan")
@login_required
def kesehatan_index():
    rows = get_db().execute(
        """SELECT kesehatan.*, ternak.kode AS kode_ternak
           FROM kesehatan JOIN ternak ON ternak.id = kesehatan.ternak_id
           ORDER BY kesehatan.id DESC"""
    ).fetchall()
    animals = get_db().execute("SELECT id, kode FROM ternak ORDER BY kode").fetchall()
    return render_template("kesehatan/index.html", rows=rows, animals=animals)

@app.route("/kesehatan/tambah", methods=["GET", "POST"])
@role_required("admin")
def kesehatan_add():
    db = get_db()
    animals = db.execute("SELECT id, kode FROM ternak ORDER BY kode").fetchall()
    if request.method == "POST":
        f = request.form
        try:
            db.execute("""INSERT INTO kesehatan (ternak_id, tanggal, keluhan, tindakan, status)
                          VALUES (?, ?, ?, ?, ?)""",
                       (int(f["ternak_id"]), f["tanggal"], f["keluhan"].strip(),
                        f.get("tindakan","").strip(), f.get("status","Sehat")))
            db.commit()
            flash("Catatan kesehatan ditambahkan.", "success")
            return redirect(url_for("kesehatan_index"))
        except Exception:
            db.rollback()
            flash("Gagal menyimpan. Pastikan data ternak tersedia.", "error")
    return render_template("kesehatan/form.html", row=None, animals=animals)

@app.route("/kesehatan/<int:item_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def kesehatan_edit(item_id):
    db = get_db()
    row = db.execute("SELECT * FROM kesehatan WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        abort(404)
    animals = db.execute("SELECT id, kode FROM ternak ORDER BY kode").fetchall()
    if request.method == "POST":
        f = request.form
        try:
            db.execute("""UPDATE kesehatan SET ternak_id=?, tanggal=?, keluhan=?, tindakan=?, status=?
                          WHERE id=?""",
                       (int(f["ternak_id"]), f["tanggal"], f["keluhan"].strip(),
                        f.get("tindakan","").strip(), f.get("status","Sehat"), item_id))
            db.commit()
            flash("Catatan kesehatan diperbarui.", "success")
            return redirect(url_for("kesehatan_index"))
        except Exception:
            db.rollback()
            flash("Gagal memperbarui catatan.", "error")
    return render_template("kesehatan/form.html", row=row, animals=animals)

@app.post("/kesehatan/<int:item_id>/hapus")
@role_required("admin")
def kesehatan_delete(item_id):
    db = get_db()
    db.execute("DELETE FROM kesehatan WHERE id = ?", (item_id,))
    db.commit()
    flash("Catatan kesehatan dihapus.", "success")
    return redirect(url_for("kesehatan_index"))

@app.route("/admin/users")
@role_required("admin")
def users_index():
    users = get_db().execute("SELECT id, username, role FROM users ORDER BY id").fetchall()
    return render_template("admin/users.html", users=users)

@app.route("/admin/users/tambah", methods=["GET", "POST"])
@role_required("admin")
def users_add():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        password_confirm = request.form.get("password_confirm", "")
        db = get_db()

        if len(username) < 3 or len(username) > 30:
            flash("Username harus terdiri dari 3 sampai 30 karakter.", "error")
        elif not username.replace("_", "").replace(".", "").isalnum():
            flash("Username hanya boleh berisi huruf, angka, titik, dan garis bawah.", "error")
        elif len(password) < 8:
            flash("Password minimal 8 karakter.", "error")
        elif password != password_confirm:
            flash("Konfirmasi password tidak sama.", "error")
        elif db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone():
            flash("Username sudah digunakan. Pilih username lain.", "error")
        else:
            db.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
                (username, generate_password_hash(password))
            )
            db.commit()
            flash(f"Akun peternak '{username}' berhasil dibuat.", "success")
            return redirect(url_for("users_index"))

    return render_template("admin/user_form.html")

@app.errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, message="Akses ditolak."), 403

@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, message="Halaman tidak ditemukan."), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
