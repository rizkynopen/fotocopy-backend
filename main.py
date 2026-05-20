from fastapi import FastAPI, Depends, File, UploadFile
from sqlalchemy import text
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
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
