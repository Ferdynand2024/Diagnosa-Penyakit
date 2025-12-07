import pandas as pd
import numpy as np
import shutil

class CBRSystem:
    def __init__(self, csv_path="gejala.csv"):
        self.csv_path = csv_path
        self.cases = pd.read_csv(csv_path)

        # --- Identifikasi kolom diagnosis ---
        possible = [c for c in self.cases.columns if c.lower() in ("disease", "diagnosis", "penyakit", "diagnosa")]
        self.disease_col = possible[0] if possible else self.cases.columns[0]

        # --- Identifikasi kolom numeric ---
        self.numeric_cols = []
        for c in self.cases.columns:
            cl = c.lower()
            if any(k in cl for k in ["age", "blood", "cholesterol"]):
                self.numeric_cols.append(c)

        # fallback: kolom dengan nilai unik > 10 dianggap numeric
        if not self.numeric_cols:
            for c in self.cases.columns:
                if c != self.disease_col and self.cases[c].nunique() > 10:
                    self.numeric_cols.append(c)

        # --- Identifikasi kolom gender ---
        self.gender_col = None
        for c in self.cases.columns:
            if "gender" in c.lower() or "sex" in c.lower():
                self.gender_col = c
                break

        # --- Identifikasi kolom gejala (selain disease, numeric, gender) ---
        exclude = set(self.numeric_cols + [self.disease_col])
        if self.gender_col:
            exclude.add(self.gender_col)

        self.symptom_cols = [c for c in self.cases.columns if c not in exclude]

        # Kolom yang ditampilkan
        self.display_cols = self.symptom_cols + self.numeric_cols + ([self.gender_col] if self.gender_col else [])

        # --- Hitung rentang nilai numeric untuk similarity ---
        self.ranges = {}
        for c in self.numeric_cols:
            arr = pd.to_numeric(self.cases[c], errors="coerce").dropna()
            if len(arr) > 0:
                self.ranges[c] = arr.max() - arr.min() if arr.max() != arr.min() else 1.0
            else:
                self.ranges[c] = 1.0

        # --- Nilai gender unik ---
        if self.gender_col:
            self.gender_values = sorted(self.cases[self.gender_col].dropna().unique().tolist())
        else:
            self.gender_values = ["Male", "Female", "Other"]

    # =====================================================================
    # SIMILARITY
    # =====================================================================
    def similarity(self, case1, case2):
        """
        Similarity between two cases in [0,1]
        """

        def to01(x):
            if isinstance(x, str):
                x = x.strip().lower()
                if x in ["yes", "true", "1", "y"]:
                    return 1
                else:
                    return 0
            try:
                return 1 if int(x) == 1 else 0
            except:
                return 0

        score = 0.0
        weight_sum = 0.0

        # --- Similarity gejala binary ---
        for c in self.symptom_cols:
            w = 2.0
            v1 = to01(case1.get(c, 0))
            v2 = to01(case2.get(c, 0))

            if v1 == 1 and v2 == 1:
                score += w

            weight_sum += w

        # --- Similarity kolom numeric ---
        for c in self.numeric_cols:
            w = 1.0
            try:
                v1 = float(case1.get(c, 0))
                v2 = float(case2.get(c, 0))
            except:
                continue

            rng = self.ranges.get(c, 1.0) or 1.0
            sim = 1 - (abs(v1 - v2) / rng)
            if sim < 0:
                sim = 0

            score += w * sim
            weight_sum += w

        # --- Similarity gender ---
        if self.gender_col:
            w = 0.5
            if str(case1.get(self.gender_col)).lower() == str(case2.get(self.gender_col)).lower():
                score += w
            weight_sum += w

        return score / weight_sum if weight_sum else 0.0

    # =====================================================================
    # RETRIEVE
    # =====================================================================
    def retrieve(self, query, k=5):
        sims = []

        for _, row in self.cases.iterrows():
            case = row.to_dict()
            sim = self.similarity(query, case)
            case_output = {**case, "similarity": round(float(sim), 4)}
            sims.append(case_output)

        sims_sorted = sorted(sims, key=lambda x: x["similarity"], reverse=True)
        return sims_sorted[:k]

    # =====================================================================
    # REUSE
    # =====================================================================
    def reuse(self, topk):
        votes = {}

        for c in topk:
            diag = c.get(self.disease_col)
            w = c.get("similarity", 0)
            votes[diag] = votes.get(diag, 0) + w

        if not votes:
            return "Tidak Diketahui"

        return max(votes.items(), key=lambda x: x[1])[0]

    # =====================================================================
    # RETAIN
    # =====================================================================
    def retain(self, new_case):
        # Siapkan dictionary sesuai kolom asli
        to_append = {}

        for col in self.cases.columns:
            if col in new_case:
                to_append[col] = new_case[col]
            else:
                if col in self.symptom_cols:
                    to_append[col] = 0
                elif col in self.numeric_cols:
                    to_append[col] = 0
                elif col == self.disease_col:
                    to_append[col] = "Unknown"
                elif col == self.gender_col:
                    to_append[col] = new_case.get("Gender", "")
                else:
                    to_append[col] = ""

        df_new = pd.DataFrame([to_append])

        # Backup file lama
        backup = self.csv_path + ".bak"
        shutil.copy(self.csv_path, backup)

        # Simpan kasus baru
        df_all = pd.concat([self.cases, df_new], ignore_index=True)
        df_all.to_csv(self.csv_path, index=False)

        # Reload
        self.cases = pd.read_csv(self.csv_path)
