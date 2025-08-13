# Gunakan image Python resmi sebagai base image
# Pilih versi Python yang sesuai dengan kebutuhan Anda (misalnya 3.9-slim-buster untuk ukuran yang lebih kecil)
FROM python:3.9-slim
# Tetapkan direktori kerja di dalam container
WORKDIR /app

# Salin file requirements.txt ke direktori kerja
# Ini dilakukan sebelum menyalin kode aplikasi untuk memanfaatkan Docker cache
COPY requirements.txt .

# Instal dependensi Python
# --no-cache-dir untuk menghindari penyimpanan cache pip, mengurangi ukuran image
# -r requirements.txt untuk menginstal semua paket dari file
RUN pip install --no-cache-dir -r requirements.txt

# Salin semua file aplikasi ke direktori kerja di dalam container
COPY . .

# Buat port 5000 tersedia untuk diakses dari luar container
EXPOSE 5000

# Perintah untuk menjalankan aplikasi menggunakan Gunicorn
# app:app -> app (nama file Python Anda tanpa .py) : app (nama instance Flask Anda)
# -b 0.0.0.0:5000 -> mengikat Gunicorn ke semua antarmuka di port 5000
# -w 4 -> jumlah worker Gunicorn (disarankan 2 * CPU_CORES + 1 atau disesuaikan)
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "4", "app:app"]