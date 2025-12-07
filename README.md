# CBR Streamlit App - Menentukan Penyakit berdasarkan Gejala dan Profil Pasien

Deskripsi singkat:
- Implementasi Case-Based Reasoning (CBR) dengan siklus lengkap: Retrieve, Reuse, Revise, Retain.
- Aplikasi web dibuat menggunakan Streamlit.
- Dataset: gejala.csv (disertakan).

Cara menjalankan (lokal):
1. Install dependencies: `pip install -r requirements.txt`
2. Jalankan app: `streamlit run app.py`
3. Aplikasi akan tampil di browser pada http://localhost:8501

Catatan:
- Field diagnosis diperkirakan dari kolom bernama 'Disease' di dataset.
- Untuk menyimpan kasus baru (retain), gunakan tombol di UI; aplikasi akan menambahkan baris ke `gejala.csv` dan membuat backup `gejala.csv.bak`.