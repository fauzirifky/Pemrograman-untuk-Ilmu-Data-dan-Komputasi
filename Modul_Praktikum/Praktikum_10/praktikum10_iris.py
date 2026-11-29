"""Praktikum 10 (laboratorium): clustering Iris dari iris.csv yang diunduh mahasiswa."""
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

# Unduh dahulu iris.csv dari:
# https://raw.githubusercontent.com/mwaskom/seaborn-data/master/iris.csv
iris = pd.read_csv("iris.csv")
print(iris.head())
print("Ukuran data:", iris.shape)
print("Nilai hilang:\n", iris.isna().sum())

fitur = ["sepal_length", "sepal_width"]
kerja = iris.dropna(subset=fitur).copy()
X = kerja[fitur].to_numpy()

model = KMeans(n_clusters=3, random_state=7, n_init=10)
kerja["cluster"] = model.fit_predict(X)
print("Jumlah setiap cluster:\n", kerja["cluster"].value_counts().sort_index())
print("Centroid:\n", model.cluster_centers_)
print("Inertia:", model.inertia_)
kerja.to_csv("iris_hasil_cluster.csv", index=False)

plt.figure(figsize=(7, 5))
plt.scatter(kerja["sepal_length"], kerja["sepal_width"],
            c=kerja["cluster"], cmap="viridis", alpha=0.7)
plt.scatter(model.cluster_centers_[:, 0], model.cluster_centers_[:, 1],
            marker="X", c="red", s=140, label="Centroid")
plt.xlabel("Panjang sepal (cm)")
plt.ylabel("Lebar sepal (cm)")
plt.title("Pengelompokan data Iris dengan k-Means")
plt.legend()
plt.tight_layout()
plt.savefig("iris_cluster.png", dpi=150)
plt.show()
