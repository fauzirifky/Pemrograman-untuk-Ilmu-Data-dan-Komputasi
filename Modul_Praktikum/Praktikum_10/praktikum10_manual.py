"""Praktikum 10: contoh satu iterasi k-Means dengan empat titik."""

def jarak(p, q):
    total = 0.0
    for i in range(len(p)):
        total += (p[i] - q[i])**2
    return total**0.5


def pilih_cluster(titik, centroid):
    semua_jarak = [jarak(titik, c) for c in centroid]
    return semua_jarak.index(min(semua_jarak))


def perbarui_centroid(data, label, k):
    centroid_baru = []
    for j in range(k):
        anggota = [data[i] for i in range(len(data)) if label[i] == j]
        if not anggota:
            raise ValueError("Ada kelompok tanpa anggota")
        pusat = []
        for kolom in range(len(data[0])):
            rata = sum(t[kolom] for t in anggota) / len(anggota)
            pusat.append(rata)
        centroid_baru.append(pusat)
    return centroid_baru


data = [[1, 1], [1, 2], [5, 5], [6, 5]]
centroid = [[1, 1], [5, 5]]
label = [pilih_cluster(t, centroid) for t in data]
centroid = perbarui_centroid(data, label, k=2)
J = sum(jarak(data[i], centroid[label[i]])**2 for i in range(len(data)))
print("Keanggotaan :", label)
print("Centroid    :", centroid)
print("Nilai J     :", J)
