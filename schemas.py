from pydantic import BaseModel

# ==========================================
# SKEMA UNTUK LAYANAN (DAFTAR HARGA)
# ==========================================


# 1. Skema dasar yang dibutuhkan
class LayananBase(BaseModel):
    nama_layanan: str
    harga_per_halaman: float


# 2. Skema saat admin ingin menambah layanan baru
class LayananCreate(LayananBase):
    pass


# 3. Skema saat backend mengirim data layanan ke frontend
class LayananResponse(LayananBase):
    id: int

    class Config:
        from_attributes = (
            True  # Mengizinkan Pydantic membaca data dari SQLAlchemy (Database)
        )


# ==========================================
# SKEMA UNTUK PESANAN (ORDER)
# ==========================================


# Data yang dikirim dari frontend saat pelanggan membuat pesanan
class PesananCreate(BaseModel):
    user_id: int
    layanan_id: int
    jumlah_halaman: int
    file_path: str


# Data yang akan dikembalikan oleh backend kepada frontend (sebagai konfirmasi)
class PesananResponse(BaseModel):
    id: int
    user_id: int
    layanan_id: int
    jumlah_halaman: int
    file_path: str
    status: str
    total_harga: float

    class Config:
        from_attributes = True  # Agar Pydantic bisa membaca model dari SQLAlchemy
