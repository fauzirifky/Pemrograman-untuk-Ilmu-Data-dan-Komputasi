"""Praktikum 10: memuat Iris dari scikit-learn dan memvisualisasikan klaster."""

import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.cluster import KMeans

# Dataset sudah tersedia bersama scikit-learn; tidak perlu unduh CSV.
iris_data = load_iris()
iris = pd.DataFrame(data=iris_data.data, columns=iris_data.feature_names)
iris["target"] = iris_data.target

print(iris.head())
print("Ukuran data:", iris.shape)
print("Nilai hilang:\n", iris.isna().sum())

# Kolom target tidak dipakai untuk membentuk klaster.
fitur = ["sepal length (cm)", "sepal width (cm)"]
kerja = iris.dropna(subset=fitur).copy()
X = kerja[fitur].to_numpy()

model = KMeans(n_clusters=3, random_state=7, n_init=10)
kerja["cluster"] = model.fit_predict(X)

print("Jumlah anggota per klaster:\n",
      kerja["cluster"].value_counts().sort_index())
print("Koordinat centroid:\n", model.cluster_centers_)
kerja.to_csv("iris_hasil_cluster.csv", index=False)

plt.figure(figsize=(7, 5))
plt.scatter(kerja[fitur[0]], kerja[fitur[1]],
            c=kerja["cluster"], cmap="viridis", alpha=0.7)
plt.scatter(model.cluster_centers_[:, 0], model.cluster_centers_[:, 1],
            c="red", marker="X", s=140, label="Centroid")
plt.xlabel(fitur[0])
plt.ylabel(fitur[1])
plt.title("Klaster bunga Iris berdasarkan ukuran sepal")
plt.legend()
plt.tight_layout()
plt.savefig("iris_cluster.png", dpi=150)
plt.show()

# LATIHAN: ulangi untuk k=2 dan k=4, lalu pasangan fitur petal.
