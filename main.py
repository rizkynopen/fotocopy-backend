from fastapi import FastAPI, Depends, File, UploadFile, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import schemas
import os
import shutil

# Membuat kerangka utama aplikasi FastAPI
app = FastAPI(title="Fotocopy Online API", version="1.0.0")

# Membuat semua tabel yang sudah didefinisikan di models.py ke dalam database
models.Base.metadata.create_all(bind=engine)


# Fungsi khusus untuk membuka koneksi database tiap kali ada yang mengakses website,
# dan langsung menutupnya kembali setelah selesai agar tidak berat.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Rute utama (Halaman depan)
@app.get("/")
def read_root():
    return {"message": "Selamat! Mesin Backend Toko Fotocopy Online sudah menyala."}


# Rute khusus untuk mengecek keberhasilan koneksi ke phpMyAdmin
@app.get("/cek-database")
def cek_koneksi_db(db: Session = Depends(get_db)):
    try:
        # Mencoba mengetuk pintu MySQL dengan perintah ringan
        db.execute(text("SELECT 1"))
        return {
            "status": "Sukses",
            "pesan": "Luar Biasa! Backend berhasil terhubung secara penuh ke database phpMyAdmin.",
        }
    except Exception as e:
        return {
            "status": "Gagal",
            "pesan": f"Ups, koneksi gagal. Error lengkapnya: {str(e)}",
        }


# ---------------------------------------------------------
# FITUR UPLOAD FILE DOKUMEN (PDF/WORD)
# ---------------------------------------------------------

# Memastikan folder 'uploads' selalu ada
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


@app.post("/upload-dokumen")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Menentukan lokasi akhir penyimpanan file
        file_location = f"{UPLOAD_DIR}/{file.filename}"

        # Proses menyimpan (menulis) file secara fisik ke dalam folder
        with open(file_location, "wb+") as file_object:
            shutil.copyfileobj(file.file, file_object)

        return {
            "status": "Sukses",
            "pesan": f"Mantap! File '{file.filename}' berhasil diamankan oleh backend.",
            "lokasi_file": file_location,
        }
    except Exception as e:
        return {"status": "Gagal", "pesan": f"Gagal mengunggah file. Error: {str(e)}"}


# ---------------------------------------------------------
# FITUR LAYANAN & HARGA
# ---------------------------------------------------------


# 1. API untuk menambahkan layanan baru (Misal: oleh Admin)
@app.post("/layanan", response_model=schemas.LayananResponse)
def tambah_layanan(layanan: schemas.LayananCreate, db: Session = Depends(get_db)):
    # Mengubah data dari Pydantic (schema) menjadi bentuk SQLAlchemy (model)
    db_layanan = models.Layanan(
        nama_layanan=layanan.nama_layanan, harga_per_halaman=layanan.harga_per_halaman
    )
    db.add(db_layanan)  # Menyiapkan data untuk disimpan
    db.commit()  # Menyimpan permanen ke database MySQL
    db.refresh(db_layanan)  # Mengambil data terbaru (termasuk ID yang dibuat otomatis)

    return db_layanan


# 2. API untuk melihat semua daftar layanan (Untuk ditampilkan ke Pelanggan)
@app.get("/layanan", response_model=list[schemas.LayananResponse])
def lihat_semua_layanan(db: Session = Depends(get_db)):
    daftar_layanan = db.query(models.Layanan).all()
    return daftar_layanan


# ---------------------------------------------------------
# FITUR PEMESANAN (ORDER)
# ---------------------------------------------------------


@app.post("/pesanan", response_model=schemas.PesananResponse)
def buat_pesanan(pesanan: schemas.PesananCreate, db: Session = Depends(get_db)):
    # 1. Cek apakah layanan yang dipilih ada di database
    layanan = (
        db.query(models.Layanan).filter(models.Layanan.id == pesanan.layanan_id).first()
    )
    if not layanan:
        raise HTTPException(status_code=404, detail="Layanan tidak ditemukan.")

    # 2. Mesin Kasir: Hitung total harga otomatis
    # Total = Harga per halaman x Jumlah halaman
    total = layanan.harga_per_halaman * pesanan.jumlah_halaman

    # 3. Simpan data pesanan ke database
    db_pesanan = models.Pesanan(
        user_id=pesanan.user_id,
        layanan_id=pesanan.layanan_id,
        jumlah_halaman=pesanan.jumlah_halaman,
        file_path=pesanan.file_path,
        total_harga=total,
    )
    db.add(db_pesanan)
    db.commit()
    db.refresh(db_pesanan)

    return db_pesanan


# ---------------------------------------------------------
# FITUR HISTORI PESANAN
# ---------------------------------------------------------


@app.get("/pesanan/{user_id}", response_model=list[schemas.PesananResponse])
def ambil_histori_pesanan(user_id: int, db: Session = Depends(get_db)):
    # Mencari semua pesanan berdasarkan ID user
    histori = db.query(models.Pesanan).filter(models.Pesanan.user_id == user_id).all()

    if not histori:
        raise HTTPException(status_code=404, detail="Belum ada pesanan untuk user ini.")

    return histori
