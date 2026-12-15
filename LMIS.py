class Node:
    def __init__(self, nilai):
        self.nilai = nilai
        self.anak = []

def bangun_tree(data):
    root = Node(None)

    def tambah_anak(parent, mulai, batas):
        for i in range(mulai, len(data)):
            if batas is None or data[i] > batas:
                anak = Node(data[i])
                parent.anak.append(anak)
                tambah_anak(anak, i + 1, data[i])

    tambah_anak(root, 0, None)
    return root

def semua_path(node, path_sekarang=None, hasil=None):
    if path_sekarang is None:
        path_sekarang = []
    if hasil is None:
        hasil = []

    if node.nilai is not None:
        path_sekarang = path_sekarang + [node.nilai]

    if not node.anak:
        if path_sekarang:
            hasil.append(path_sekarang)
    else:
        for anak in node.anak:
            semua_path(anak, path_sekarang, hasil)
    return hasil

def main():
    print("=" * 50)
    print(" LARGEST MONOTONICALLY INCREASING SUBSEQUENCE")
    print("=" * 50)

    default = [4, 1, 13, 7, 0, 2, 8, 11, 3]
    print(f"Contoh urutan: {', '.join(map(str, default))}")
    masukan = input("Masukkan bilangan dipisah spasi/koma "
                    "(Enter untuk memakai contoh): ").strip()

    if masukan == "":
        data = default
    else:
        try:
            data = [int(x) for x in masukan.replace(",", " ").split()]
        except ValueError:
            print("Input tidak valid! Gunakan bilangan bulat saja.")
            return
        if not data:
            print("Urutan tidak boleh kosong.")
            return

    print(f"\nUrutan input : {data}")

    root = bangun_tree(data)
    semua = semua_path(root)
    terpanjang = max(len(p) for p in semua)
    jawaban = [p for p in semua if len(p) == terpanjang]

    print("\n--- HASIL ---")
    print(f"Panjang subsequence terpanjang : {terpanjang}")
    print("Subsequence terpanjang         :")
    for p in jawaban:
        print("  ", " -> ".join(map(str, p)))

if __name__ == "__main__":
    main()