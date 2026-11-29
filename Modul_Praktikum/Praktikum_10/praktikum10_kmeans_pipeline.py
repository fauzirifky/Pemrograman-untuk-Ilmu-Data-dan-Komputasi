"""Praktikum 10 PIDK: sumber data -> pembersihan -> k-Means MANUAL.

Kebutuhan: pip install numpy pandas matplotlib scikit-learn requests openpyxl
Contoh:
    python praktikum10_kmeans_pipeline.py --sumber sklearn
    python praktikum10_kmeans_pipeline.py --sumber kaggle --file data/Mall_Customers.csv
    python praktikum10_kmeans_pipeline.py --sumber nasa
    python praktikum10_kmeans_pipeline.py --sumber nasa --offline
    python praktikum10_kmeans_pipeline.py --sumber lokal --file data/cuaca.xlsx --fitur suhu,hujan
"""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # simpan gambar tanpa harus membuka jendela grafik
import matplotlib.pyplot as plt

# BAGIAN A: JARAK, ASSIGNMENT, UPDATE, OBJEKTIF, DAN LLOYD

def euclidean_distance(x, z):
    """Fungsi jarak Euclidean dari Praktikum 9 (dipakai ulang)."""
    x = np.asarray(x, dtype=float)
    z = np.asarray(z, dtype=float)
    return float(np.sqrt(np.sum((x - z) ** 2)))


def assignment(X, centroids):
    """Berikan indeks centroid terdekat untuk tiap baris X."""
    labels = []
    for x in X:
        jarak = [euclidean_distance(x, c) for c in centroids]
        labels.append(int(np.argmin(jarak)))
    return np.array(labels, dtype=int)


def update_centroids(X, labels, centroids_lama):
    """Rata-rata tiap cluster; cluster kosong memakai centroid sebelumnya."""
    hasil = centroids_lama.copy()
    for j in range(len(centroids_lama)):
        anggota = X[labels == j]
        if len(anggota) == 0:
            continue  # hindari rata-rata dari himpunan kosong
        jumlah = np.zeros(X.shape[1], dtype=float)
        for x in anggota:
            jumlah += x
        hasil[j] = jumlah / len(anggota)
    return hasil


def hitung_J(X, labels, centroids):
    """Sum of squared distances / within-cluster sum of squares."""
    total = 0.0
    for i, x in enumerate(X):
        c = centroids[labels[i]]
        total += float(np.sum((x - c) ** 2))
    return total


def kmeans_manual(X, k=3, m=100, seed=7, tol=1e-8):
    """Lloyd k-Means; tidak memanggil sklearn.cluster.KMeans."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or len(X) == 0 or not np.isfinite(X).all():
        raise ValueError("X harus matriks numerik 2D tanpa NaN/inf")
    unik = np.unique(X, axis=0)
    if not (1 <= k <= len(unik)):
        raise ValueError("k harus 1 s.d. jumlah titik berbeda")
    if m < 1:
        raise ValueError("m harus positif")

    rng = np.random.default_rng(seed)
    centroids = unik[rng.choice(len(unik), k, replace=False)].copy()
    print("Centroid awal (fitur terskala):\n", centroids)
    labels_lama = None
    riwayat = []
    for it in range(1, m + 1):
        labels = assignment(X, centroids)
        baru = update_centroids(X, labels, centroids)
        j_iter = hitung_J(X, labels, baru)
        pergeseran = max(euclidean_distance(a, b)
                         for a, b in zip(centroids, baru))
        riwayat.append({"iterasi": it, "J": j_iter,
                        "pergeseran_centroid": pergeseran})
        stabil = labels_lama is not None and np.array_equal(labels, labels_lama)
        centroids = baru
        print(f"Iterasi {it:02d}: J={j_iter:.6f}, "
              f"pergeseran={pergeseran:.6f}")
        if stabil or pergeseran <= tol:
            break
        labels_lama = labels.copy()

    # Selaraskan keanggotaan dengan centroid final untuk output.
    labels = assignment(X, centroids)
    centroids = update_centroids(X, labels, centroids)
    J_final = hitung_J(X, labels, centroids)
    return labels, centroids, pd.DataFrame(riwayat), J_final


def uji_manual_empat_titik():
    X = np.array([[1., 1.], [1., 2.], [4., 4.], [5., 4.]])
    C0 = np.array([[1., 1.], [5., 4.]])
    label = assignment(X, C0)
    C1 = update_centroids(X, label, C0)
    J = hitung_J(X, label, C1)
    assert np.array_equal(label, [0, 0, 1, 1])
    assert np.allclose(C1, [[1., 1.5], [4.5, 4.]])
    assert np.isclose(J, 1.0)
    assert np.isclose(euclidean_distance([0, 0], [3, 4]), 5.0)
    print("Uji 4 titik: PASS, J =", J)

# BAGIAN B: TIGA SUMBER DATA DAN SATU OPSI FILE LOKAL

def muat_sklearn():
    from sklearn.datasets import load_iris
    # Gunakan fitur, BUKAN label spesies, sebab k-Means tanpa label.
    df = load_iris(as_frame=True).data.copy()
    fitur = ["sepal length (cm)", "petal length (cm)"]
    return df, fitur


def muat_kaggle(file_csv):
    lokasi = Path(file_csv)
    if not lokasi.is_file():
        raise FileNotFoundError(
            "Unduh Mall_Customers.csv dari "
            "https://www.kaggle.com/datasets/vjchoudhary7/"
            "customer-segmentation-tutorial-in-python "
            "dan simpan ke data/Mall_Customers.csv")
    df = pd.read_csv(lokasi)
    fitur = ["Annual Income (k$)", "Spending Score (1-100)"]
    return df, fitur


def muat_nasa(cache_csv, offline=False, latitude=-5.45, longitude=105.27,
              awal="20240101", akhir="20241231"):
    """NASA POWER daily point API: contoh lokasi Bandar Lampung."""
    cache = Path(cache_csv)
    if offline:
        if not cache.is_file():
            raise FileNotFoundError("Cache NASA belum ada; jalankan tanpa --offline")
        df = pd.read_csv(cache)
    else:
        import requests
        url = "https://power.larc.nasa.gov/api/temporal/daily/point"
        params = {"parameters": "T2M,PRECTOTCORR,RH2M",
                  "community": "AG", "latitude": latitude,
                  "longitude": longitude, "start": awal, "end": akhir,
                  "format": "JSON"}
        try:
            respons = requests.get(url, params=params, timeout=60)
            respons.raise_for_status()
            payload = respons.json()
            parameter = payload["properties"]["parameter"]
            df = pd.DataFrame(parameter)  # indeks YYYYMMDD -> baris
            df.index.name = "tanggal"
            df = df.reset_index()
        except (requests.RequestException, KeyError, ValueError) as exc:
            raise RuntimeError("Gagal memuat NASA POWER; periksa internet/parameter") from exc
        cache.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(cache, index=False)
        print("NASA POWER disimpan ke:", cache)
    return df, ["T2M", "PRECTOTCORR"]


def muat_lokal(path, fitur_str):
    lokasi = Path(path)
    if not lokasi.is_file():
        raise FileNotFoundError(f"File lokal tidak ditemukan: {lokasi}")
    if lokasi.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(lokasi)
    elif lokasi.suffix.lower() == ".csv":
        df = pd.read_csv(lokasi)
    else:
        raise ValueError("File lokal harus CSV/Excel")
    fitur = [f.strip() for f in fitur_str.split(",") if f.strip()]
    if len(fitur) < 2:
        raise ValueError("Sebutkan minimal dua fitur: --fitur suhu,hujan")
    return df, fitur

# BAGIAN C: PEMBERSIHAN, NORMALISASI, CLUSTERING, DAN OUTPUT

def bersihkan_dan_skala(df, fitur):
    df = df.copy()
    for f in fitur:
        if f not in df.columns:
            raise KeyError(f"Kolom {f!r} tidak ada. Kolom tersedia: {list(df.columns)}")
        df[f] = pd.to_numeric(df[f], errors="coerce")
        df[f] = df[f].replace([-999, -9999], np.nan)  # nilai hilang API

    n_awal = len(df)
    df = df.dropna(subset=fitur).drop_duplicates().reset_index(drop=True)
    X = df[fitur].to_numpy(dtype=float)
    if len(X) < 2:
        raise ValueError("Data valid terlalu sedikit setelah pembersihan")
    nilai_min, nilai_max = X.min(axis=0), X.max(axis=0)
    rentang = nilai_max - nilai_min
    if np.any(np.isclose(rentang, 0)):
        raise ValueError("Ada fitur konstan; buang/ganti fitur tersebut")
    X_skala = (X - nilai_min) / rentang  # min-max per fitur
    print(f"Data awal: {n_awal}; setelah pembersihan: {len(df)}")
    print("Fitur:", fitur)
    return df, X, X_skala, nilai_min, rentang


def simpan_gambar(X_asli, labels, centroids_asli, fitur, lokasi):
    fig, ax = plt.subplots(figsize=(7.2, 5))
    ax.scatter(X_asli[:, 0], X_asli[:, 1], c=labels, cmap="tab10",
               s=25, alpha=0.7)
    ax.scatter(centroids_asli[:, 0], centroids_asli[:, 1],
               c="black", marker="x", s=120, linewidths=2)
    ax.set_xlabel(fitur[0]); ax.set_ylabel(fitur[1])
    ax.set_title("k-Means manual: warna = cluster, x = centroid")
    fig.tight_layout(); fig.savefig(lokasi, dpi=160); plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Praktikum 10: k-Means manual")
    parser.add_argument("--sumber", choices=["sklearn", "kaggle", "nasa", "lokal"],
                        default="sklearn")
    parser.add_argument("--file", default="data/Mall_Customers.csv")
    parser.add_argument("--fitur", default="")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--m", type=int, default=100, help="maksimum m iterasi")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--awal", default="20240101")
    parser.add_argument("--akhir", default="20241231")
    parser.add_argument("--lat", type=float, default=-5.45)
    parser.add_argument("--lon", type=float, default=105.27)
    args = parser.parse_args()

    uji_manual_empat_titik()
    if args.sumber == "sklearn":
        df, fitur = muat_sklearn()
    elif args.sumber == "kaggle":
        df, fitur = muat_kaggle(args.file)
    elif args.sumber == "nasa":
        cache = (f"data/nasa_{args.lat:+.3f}_{args.lon:+.3f}_"
                 f"{args.awal}_{args.akhir}.csv")
        df, fitur = muat_nasa(cache, args.offline, args.lat, args.lon,
                              args.awal, args.akhir)
    else:
        df, fitur = muat_lokal(args.file, args.fitur)

    folder = Path("hasil_p10") / args.sumber
    folder.mkdir(parents=True, exist_ok=True)
    df.to_csv(folder / "01_data_mentah.csv", index=False)
    bersih, X_asli, X, minimum, rentang = bersihkan_dan_skala(df, fitur)
    bersih.to_csv(folder / "02_data_bersih.csv", index=False)
    labels, centroid, riwayat, J = kmeans_manual(
        X, k=args.k, m=args.m, seed=args.seed)
    bersih["cluster"] = labels
    bersih.to_csv(folder / "03_hasil_cluster.csv", index=False)
    riwayat.to_csv(folder / "04_riwayat_iterasi.csv", index=False)
    centroid_asli = centroid * rentang + minimum
    pd.DataFrame(centroid_asli, columns=fitur).to_csv(
        folder / "05_centroid_asli.csv", index=False)
    simpan_gambar(X_asli, labels, centroid_asli, fitur,
                  folder / "06_scatter_cluster.png")
    print("\nJumlah anggota:\n", bersih["cluster"].value_counts().sort_index())
    print("Centroid (satuan asli):\n", centroid_asli)
    print(f"J final (ruang min-max) = {J:.6f}")
    print("Output tersimpan di:", folder)


if __name__ == "__main__":
    main()
