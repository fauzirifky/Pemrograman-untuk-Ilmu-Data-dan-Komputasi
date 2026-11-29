"""Tugas mandiri: hanya pemeriksaan awal data Kaggle, bukan penyelesaian tugas."""
import pandas as pd

# Unduh Mall_Customers.csv dari halaman dataset Kaggle.
data = pd.read_csv("Mall_Customers.csv")
print(data.head())
print(data.info())
print(data.isna().sum())

fitur = ["Annual Income (k$)", "Spending Score (1-100)"]
X = data[fitur].dropna()
print("Banyak data siap dianalisis:", len(X))

# Lanjutkan sendiri: pilih k, jalankan k-Means, tampilkan scatter plot,
# ringkasan centroid/klaster, dan interpretasi.
