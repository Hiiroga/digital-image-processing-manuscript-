import streamlit as st
import cv2
import numpy as np
from PIL import Image
import io

st.set_page_config(page_title="Restorasi Manuskrip Kuno", layout="wide")

st.title("Pemulihan Keterbacaan Teks pada Manuskrip Kuno")
st.markdown("""
**Tim Peneliti:**
1. Yudhistira Maulana Samaratungga (103012330011)
2. Muhammad Ragil Sahyuda (103012330026)

Aplikasi ini memulihkan keterbacaan teks pada manuskrip kuno menggunakan teknik
Pengolahan Citra Digital tradisional tanpa *Machine Learning*.
""")
st.divider()

# ── Sidebar ──────────────────────────────────────────────────────────────────

st.sidebar.header("Pengaturan Parameter")

st.sidebar.subheader("1. Median Filter")
st.sidebar.caption("Mereduksi noise salt-and-pepper sebelum binarisasi.")
median_ksize = st.sidebar.slider("Ukuran Kernel Median", min_value=3, max_value=11, value=3, step=2)

st.sidebar.subheader("2. Adaptive Thresholding (Gaussian)")
st.sidebar.caption("Memisahkan teks dari latar belakang secara adaptif per blok.")
block_size = st.sidebar.slider("Block Size", min_value=3, max_value=99, value=21, step=2)
c_value = st.sidebar.slider("Konstanta C", min_value=-20, max_value=30, value=10)

st.sidebar.subheader("3. Operasi Morfologi")
st.sidebar.caption("Membersihkan noise sisa atau menyambung karakter yang terputus.")
morph_type = st.sidebar.selectbox(
    "Jenis Operasi Morfologi",
    ["Tidak Ada", "Erosion", "Dilation", "Opening", "Closing"]
)
morph_ksize = st.sidebar.slider("Ukuran Kernel Morfologi", min_value=1, max_value=15, value=3, step=2)
morph_iter = st.sidebar.slider("Iterasi", min_value=1, max_value=5, value=1)

st.sidebar.info("""
**Panduan Morfologi (teks hitam di atas putih):**
- **Erosion:** Mengikis piksel tepi teks → huruf menipis, noise kecil hilang.
- **Dilation:** Memperluas piksel tepi teks → huruf menebal, celah kecil tertutup.
- **Opening:** Erosion lalu Dilation → menghapus bintik noise kecil.
- **Closing:** Dilation lalu Erosion → menutup lubang/celah pada huruf.
""")

# ── Upload Gambar ─────────────────────────────────────────────────────────────

uploaded_file = st.file_uploader(
    "Unggah citra manuskrip (JPG, JPEG, PNG)",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is None:
    st.info("Silakan unggah gambar manuskrip kuno untuk melihat hasil pemrosesan secara langsung.")
    st.stop()

# ── Pipeline Pemrosesan ───────────────────────────────────────────────────────

image_pil = Image.open(uploaded_file)
image_np = np.array(image_pil)

# Konversi ke BGR agar kompatibel dengan fungsi OpenCV
if image_np.ndim == 3:
    if image_np.shape[2] == 4:
        image_bgr = cv2.cvtColor(image_np, cv2.COLOR_RGBA2BGR)
    else:
        image_bgr = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
else:
    image_bgr = image_np  # sudah grayscale

# Tahap 1: Grayscale
gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)

# Tahap 2: Median Filter
filtered = cv2.medianBlur(gray, median_ksize)

# Tahap 3: Adaptive Gaussian Thresholding
binary = cv2.adaptiveThreshold(
    filtered,
    255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    block_size,
    c_value
)

# Tahap 4: Operasi Morfologi
kernel = np.ones((morph_ksize, morph_ksize), np.uint8)

if morph_type == "Erosion":
    result = cv2.erode(binary, kernel, iterations=morph_iter)
elif morph_type == "Dilation":
    result = cv2.dilate(binary, kernel, iterations=morph_iter)
elif morph_type == "Opening":
    result = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=morph_iter)
elif morph_type == "Closing":
    result = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=morph_iter)
else:
    result = binary

# ── Tampilan Hasil ────────────────────────────────────────────────────────────

st.subheader("Perbandingan Tahapan Pemrosesan")

col1, col2 = st.columns(2)
with col1:
    st.markdown("**Citra Asli**")
    st.image(image_pil, use_container_width=True)

with col2:
    st.markdown("**Grayscale**")
    st.image(gray, use_container_width=True)

st.divider()

col3, col4 = st.columns(2)
with col3:
    st.markdown(f"**Setelah Median Filter** (kernel {median_ksize}×{median_ksize})")
    st.image(filtered, use_container_width=True)

with col4:
    st.markdown(f"**Setelah Adaptive Threshold** (block={block_size}, C={c_value})")
    st.image(binary, use_container_width=True)

st.divider()

morph_label = morph_type if morph_type != "Tidak Ada" else "Tanpa Morfologi"
st.markdown(f"**Hasil Akhir — {morph_label}**")
st.image(result, use_container_width=True)

# ── Tombol Unduh ──────────────────────────────────────────────────────────────

buf = io.BytesIO()
Image.fromarray(result).save(buf, format="PNG")

st.download_button(
    label="Unduh Hasil Restorasi",
    data=buf.getvalue(),
    file_name="hasil_restorasi_manuskrip.png",
    mime="image/png",
    type="primary"
)