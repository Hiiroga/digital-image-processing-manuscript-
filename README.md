# Pemulihan Keterbacaan Teks Manuskrip Kuno

Aplikasi web berbasis Streamlit untuk memulihkan keterbacaan teks pada manuskrip kuno menggunakan teknik Pengolahan Citra Digital tradisional.

**Metode yang digunakan:**
- Median Filtering (reduksi noise salt-and-pepper)
- Adaptive Gaussian Thresholding (binarisasi adaptif)
- Operasi Morfologi: Erosion, Dilation, Opening, Closing

---

## Cara Menjalankan

1. **Install dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Jalankan aplikasi:**
   ```bash
   python -m streamlit run app.py
   ```

3. Buka browser di `http://localhost:8501`, unggah gambar manuskrip, lalu atur parameter di sidebar.

---

## Tim Peneliti 

| Nama | NIM |
|---|---|
| Yudhistira Maulana Samaratungga | 103012330011 |
| Muhammad Ragil Sahyuda | 103012330026 |
