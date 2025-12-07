import streamlit as st
import pandas as pd
from cbr import CBRSystem

st.set_page_config(page_title="CBR - Diagnosis by Symptoms", layout="centered")

st.title("Sistem Pendukung Keputusan: Menentukan Penyakit (CBR)")
st.markdown("Masukkan profil pasien dan gejala, lalu sistem akan mencari kasus serupa dari basis kasus (CBR).")

# Load cases
DATA_PATH = "gejala.csv"
cbr = CBRSystem(DATA_PATH)

with st.sidebar:
    st.header("Input Pasien")
    # detect symptom columns automatically (assume boolean or 0/1)
    symptom_cols = cbr.symptom_cols
    numeric_cols = cbr.numeric_cols
    gender_col = cbr.gender_col

    name = st.text_input("Nama (opsional)")
    age = st.number_input("Age", min_value=0, max_value=120, value=30)
    gender = st.selectbox("Gender", options=cbr.gender_values)
    bp = st.number_input("Blood Pressure", min_value=0, max_value=300, value=120)
    chol = st.number_input("Cholesterol Level", min_value=0, max_value=500, value=180)

    st.markdown("**Gejala**")
    symptoms_input = {}
    for col in symptom_cols:
        # treat values as binary present/absent
        val = st.checkbox(col, value=False)
        symptoms_input[col] = 1 if val else 0

    k = st.slider("Jumlah kasus serupa (k)", min_value=1, max_value=10, value=5)

if st.button("Cari Diagnosis"):
    query = {}
    # assemble query case
    for col in symptom_cols:
        query[col] = symptoms_input[col]
    query["Age"] = int(age)
    query["Gender"] = gender
    query["Blood Pressure"] = int(bp)
    query["Cholesterol Level"] = int(chol)

    topk = cbr.retrieve(query, k=k)
    st.subheader("Kasus Terambil (Retrieve)")
    df_topk = pd.DataFrame(topk)
    st.dataframe(df_topk[["similarity","Disease"] + cbr.display_cols])

    suggested = cbr.reuse(topk)
    st.info(f"Saran Diagnosis (Reuse): **{suggested}**")

    st.subheader("Revise / Konfirmasi")
    corrected = st.text_input("Jika diagnosis berbeda, ketikkan diagnosis yang benar (kosong = terima saran)", value="")
    if st.button("Simpan ke Basis Kasus (Retain)"):
        final_diag = suggested if corrected.strip()=="" else corrected.strip()
        # Prepare case to retain
        new_case = query.copy()
        new_case["Disease"] = final_diag
        cbr.retain(new_case)
        st.success(f"Kasus baru disimpan dengan Diagnosis: {final_diag}")

    st.caption("CBR cycle: Retrieve -> Reuse -> Revise -> Retain")