import tkinter as tk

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

def cari_node_terpanjang(root, terpanjang):
    tandai = set()

    def dfs(node, jalur, panjang):
        jalur = jalur + [node]
        if node.nilai is not None:
            panjang += 1
        if not node.anak:
            if panjang == terpanjang:
                for n in jalur:
                    tandai.add(id(n))
        else:
            for anak in node.anak:
                dfs(anak, jalur, panjang)

    dfs(root, [], 0)
    return tandai

def hitung_posisi(root):
    posisi = {}
    penghitung = [0]
    level_maks = [0]

    def atur(node, level):
        level_maks[0] = max(level_maks[0], level)
        if not node.anak:
            x = penghitung[0]
            penghitung[0] += 1
        else:
            xs = [atur(a, level + 1) for a in node.anak]
            x = sum(xs) / len(xs)
        posisi[id(node)] = (x, level)
        return x

    atur(root, 0)
    return posisi, penghitung[0], level_maks[0]

def gambar_tree(root, tandai, judul):
    posisi, jumlah_daun, level_maks = hitung_posisi(root)

    R = 16          
    JX = 40         
    JY = 70         
    MARGIN = 40

    lebar = MARGIN * 2 + max(jumlah_daun - 1, 0) * JX
    tinggi = MARGIN * 2 + level_maks * JY

    window = tk.Tk()
    window.title(judul)
    window.geometry(f"{min(lebar, 1200)}x{min(tinggi + 40, 700)}")

    tk.Label(window, text="Merah = path subsequence terpanjang",
             fg="red").pack(side=tk.TOP, anchor="w", padx=8, pady=4)

    frame = tk.Frame(window)
    frame.pack(fill=tk.BOTH, expand=True)

    canvas = tk.Canvas(frame, bg="white", scrollregion=(0, 0, lebar, tinggi))
    sb_x = tk.Scrollbar(frame, orient=tk.HORIZONTAL, command=canvas.xview)
    sb_y = tk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
    canvas.configure(xscrollcommand=sb_x.set, yscrollcommand=sb_y.set)

    sb_x.pack(side=tk.BOTTOM, fill=tk.X)
    sb_y.pack(side=tk.RIGHT, fill=tk.Y)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    canvas.bind_all("<MouseWheel>",
                    lambda e: canvas.yview_scroll(-1 * (e.delta // 120 or (1 if e.delta > 0 else -1)), "units"))
    canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
    canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

    def koordinat(node):
        x, level = posisi[id(node)]
        return MARGIN + x * JX, MARGIN + level * JY

    semua_node = []
    tumpukan = [root]
    while tumpukan:
        n = tumpukan.pop()
        semua_node.append(n)
        tumpukan.extend(n.anak)

    for n in semua_node:
        x1, y1 = koordinat(n)
        for anak in n.anak:
            x2, y2 = koordinat(anak)
            if id(anak) in tandai:
                canvas.create_line(x1, y1, x2, y2, fill="red", width=3)
            else:
                canvas.create_line(x1, y1, x2, y2, fill="gray")

    for n in semua_node:
        x, y = koordinat(n)
        if id(n) in tandai:
            isi, garis, lebar_garis = "#ffcccc", "red", 3
        else:
            isi, garis, lebar_garis = "white", "black", 1
        canvas.create_oval(x - R, y - R, x + R, y + R,
                           fill=isi, outline=garis, width=lebar_garis)
        if n.nilai is not None:
            canvas.create_text(x, y, text=str(n.nilai),
                               font=("Arial", 10, "bold"))

    window.mainloop()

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

    BATAS_DAUN = 800
    if len(semua) > BATAS_DAUN:
        print(f"\nTree terlalu besar ({len(semua)} daun) "
              f"untuk digambar, gambar dilewati.")
        return

    print("\nMembuka window gambar tree... (tutup window untuk keluar)")
    tandai = cari_node_terpanjang(root, terpanjang)
    try:
        gambar_tree(root, tandai, "Tree Largest Monotonically Increasing Subsequence")
    except tk.TclError:
        print("Tidak dapat membuka window (lingkungan tanpa tampilan grafis).")

if __name__ == "__main__":
    main()