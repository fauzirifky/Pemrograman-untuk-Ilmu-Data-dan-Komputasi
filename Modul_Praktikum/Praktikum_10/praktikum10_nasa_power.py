"""Praktikum 10: NASA POWER RH2M, PRECTOTCORR, deret waktu, dan klaster."""

import requests
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Bandar Lampung (contoh titik); 1 Januari sampai 30 Oktober 2026.
url = "https://power.larc.nasa.gov/api/temporal/daily/point"
parameter = {
    "parameters": "RH2M,PRECTOTCORR",
    "community": "AG",
    "longitude": 105.26,
    "latitude": -5.43,
    "start": "20260101",
    "end": "20261030",
    "format": "JSON"
}

respons = requests.get(url, params=parameter, timeout=120)
respons.raise_for_status()
isi = respons.json()["properties"]["parameter"]
cuaca = pd.DataFrame(isi)
cuaca.index.name = "tanggal"
cuaca = cuaca.reset_index()
cuaca["tanggal"] = pd.to_datetime(cuaca["tanggal"], format="%Y%m%d")
cuaca = cuaca.replace(-999, float("nan"))
cuaca = cuaca.dropna(subset=["RH2M", "PRECTOTCORR"])
cuaca = cuaca.sort_values("tanggal")
cuaca.to_csv("nasa_power_2026.csv", index=False)
print("Banyak hari valid:", len(cuaca))
print(cuaca.head())

# Jalankan bagian ini sebagai alternatif saat menggunakan CSV tersimpan.
# cuaca = pd.read_csv("nasa_power_2026.csv", parse_dates=["tanggal"])

plt.figure(figsize=(9, 4))
plt.plot(cuaca["tanggal"], cuaca["RH2M"])
plt.xlabel("Tanggal")
plt.ylabel("Kelembapan relatif (%)")
plt.title("RH2M harian, 1 Jan - 30 Okt 2026")
plt.tight_layout()
plt.savefig("nasa_rh2m_timeseries.png", dpi=150)
plt.show()

plt.figure(figsize=(9, 4))
plt.plot(cuaca["tanggal"], cuaca["PRECTOTCORR"])
plt.xlabel("Tanggal")
plt.ylabel("Presipitasi terkoreksi (mm/hari)")
plt.title("PRECTOTCORR harian, 1 Jan - 30 Okt 2026")
plt.tight_layout()
plt.savefig("nasa_prectotcorr_timeseries.png", dpi=150)
plt.show()

fitur = ["RH2M", "PRECTOTCORR"]
skaler = StandardScaler()
X = skaler.fit_transform(cuaca[fitur])

model = KMeans(n_clusters=3, random_state=7, n_init=10)
cuaca["cluster"] = model.fit_predict(X)
cuaca.to_csv("nasa_hasil_cluster_2026.csv", index=False)

print("Jumlah hari per klaster:\n",
      cuaca["cluster"].value_counts().sort_index())
print("Rata-rata per klaster:\n",
      cuaca.groupby("cluster")[fitur].mean())

centroid_asli = skaler.inverse_transform(model.cluster_centers_)
plt.figure(figsize=(7, 5))
plt.scatter(cuaca["RH2M"], cuaca["PRECTOTCORR"],
            c=cuaca["cluster"], cmap="viridis", alpha=0.7)
plt.scatter(centroid_asli[:, 0], centroid_asli[:, 1],
            c="red", marker="X", s=140, label="Centroid")
plt.xlabel("Kelembapan relatif (%)")
plt.ylabel("Presipitasi terkoreksi (mm/hari)")
plt.title("Klaster hari berdasarkan RH2M dan PRECTOTCORR")
plt.legend()
plt.tight_layout()
plt.savefig("nasa_cluster.png", dpi=150)
plt.show()

# LATIHAN: RH2M bulanan (rata-rata), PRECTOTCORR bulanan
# (akumulasi), diagram jumlah hari tiap klaster, dan
# grafik waktu keanggotaan klaster tiap hari.
