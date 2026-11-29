"""Praktikum 10 (laboratorium): API NASA POWER, CSV, grafik suhu, dan klaster hari."""
import requests
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Jalankan sekali saat internet tersedia untuk membuat nasa_power_2025.csv.
url = "https://power.larc.nasa.gov/api/temporal/daily/point"
parameter = {
    "parameters": "T2M,PRECTOTCORR",
    "community": "AG",
    "longitude": 105.26,
    "latitude": -5.43,
    "start": "20250101",
    "end": "20251231",
    "format": "JSON"
}
respons = requests.get(url, params=parameter, timeout=60)
respons.raise_for_status()
isi = respons.json()["properties"]["parameter"]
cuaca = pd.DataFrame(isi)
cuaca.index.name = "tanggal"
cuaca = cuaca.reset_index()
cuaca["tanggal"] = pd.to_datetime(cuaca["tanggal"], format="%Y%m%d")
cuaca = cuaca.replace(-999, float("nan"))
cuaca = cuaca.dropna(subset=["T2M", "PRECTOTCORR"])
cuaca.to_csv("nasa_power_2025.csv", index=False)
print(cuaca.head())

# Setelah tersimpan, file CSV dapat dibaca lagi tanpa permintaan API.
# cuaca = pd.read_csv("nasa_power_2025.csv", parse_dates=["tanggal"])

plt.figure(figsize=(9, 4))
plt.plot(cuaca["tanggal"], cuaca["T2M"], color="navy", linewidth=1)
plt.xlabel("Tanggal")
plt.ylabel("Suhu rata-rata (derajat C)")
plt.title("Suhu harian dari NASA POWER, tahun 2025")
plt.tight_layout()
plt.savefig("nasa_suhu_harian.png", dpi=150)
plt.show()

fitur = ["T2M", "PRECTOTCORR"]
X = StandardScaler().fit_transform(cuaca[fitur])
model = KMeans(n_clusters=3, random_state=7, n_init=10)
cuaca["cluster"] = model.fit_predict(X)
cuaca.to_csv("nasa_hasil_cluster.csv", index=False)

plt.figure(figsize=(7, 5))
plt.scatter(cuaca["T2M"], cuaca["PRECTOTCORR"],
            c=cuaca["cluster"], cmap="viridis", alpha=0.7)
plt.xlabel("Suhu (derajat C)")
plt.ylabel("Presipitasi (mm/hari)")
plt.title("Kelompok hari berdasarkan suhu dan hujan")
plt.tight_layout()
plt.savefig("nasa_cluster.png", dpi=150)
plt.show()
