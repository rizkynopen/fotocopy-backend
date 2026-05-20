from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from database import Base
import datetime


# 1. Tabel untuk menyimpan data Pelanggan / Admin
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    nama = Column(String(100))
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255))
    role = Column(String(20), default="pelanggan")  # Bisa "pelanggan" atau "admin"


# 2. Tabel untuk menyimpan Daftar Harga & Jenis Layanan
class Layanan(Base):
    __tablename__ = "layanan"

    id = Column(Integer, primary_key=True, index=True)
    nama_layanan = Column(String(100))  # Contoh: "Print Warna A4", "Jilid Spiral"
    harga_per_halaman = Column(Float)  # Contoh: 1000.0


# 3. Tabel untuk mencatat Orderan Fotocopy
class Pesanan(Base):
    __tablename__ = "pesanan"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    layanan_id = Column(
        Integer, ForeignKey("layanan.id")
    )  # Menghubungkan ke tabel layanan
    jumlah_halaman = Column(Integer)  # Jumlah halaman yang diprint
    file_path = Column(String(255))
    status = Column(String(50), default="menunggu")
    total_harga = Column(Float, default=0.0)
    tanggal = Column(DateTime, default=datetime.datetime.utcnow)
