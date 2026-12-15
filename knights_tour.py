"""
THE KNIGHT'S TOUR (8 x 8) - Tugas Praktikum Teori Graph

Pemodelan graph:
  - Vertex = petak papan, edge = gerakan kuda yang sah (knight graph).
  - Open tour   = Hamilton path  (berakhir di petak mana saja).
  - Closed tour = Hamilton cycle (berakhir di petak yang menyerang petak awal).

Cara pakai: jalankan  python3 knights_tour_simple.py
lalu isi posisi awal (mis. a1) dan jenis tour (open / closed).
"""

import random
import re

N = 8
MOVES = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
         (1, -2), (1, 2), (2, -1), (2, 1)]


# --------------------------------------------------------------------------
# 1. Knight graph: tiap petak (baris, kolom) -> daftar petak tujuan kuda
# --------------------------------------------------------------------------
def build_graph():
    adj = {}
    for r in range(N):
        for c in range(N):
            adj[(r, c)] = [(r + dr, c + dc) for dr, dc in MOVES
                           if 0 <= r + dr < N and 0 <= c + dc < N]
    return adj


def name(pos):
    """(baris, kolom) -> notasi catur, mis. (7, 0) -> 'a1'."""
    return f"{chr(ord('a') + pos[1])}{N - pos[0]}"


# --------------------------------------------------------------------------
# 2. Algoritma
# --------------------------------------------------------------------------
def warnsdorff(adj, start, rng):
    """Open tour: selalu pindah ke tetangga dengan sisa pilihan (derajat) paling sedikit."""
    visited, path = {start}, [start]
    while len(path) < len(adj):
        cands = [w for w in adj[path[-1]] if w not in visited]
        if not cands:
            return None                      # buntu -> gagal
        path.append(min(cands, key=lambda w: (
            sum(1 for x in adj[w] if x not in visited),   # derajat sisa
            rng.random())))                               # seri diacak
        visited.add(path[-1])
    return path


def to_closed(adj, path, rng, max_rotations=20000):
    """
    Ubah Hamilton path menjadi Hamilton cycle dengan 'memutar' ujung jalur:
    jika ujung path bertetangga dengan vertex ke-i, balik urutan setelah i.
    """
    path = path[:]
    index = {v: i for i, v in enumerate(path)}
    for _ in range(max_rotations):
        if path[0] in adj[path[-1]]:         # ujung menyerang petak awal -> selesai
            return path
        opts = [index[w] for w in adj[path[-1]] if index[w] < len(path) - 2]
        i = rng.choice(opts)
        path[i + 1:] = reversed(path[i + 1:])
        for k in range(i + 1, len(path)):
            index[path[k]] = k
    return None


def solve(adj, start, closed):
    rng = random.Random(2024)
    while True:
        path = warnsdorff(adj, start, rng)
        if path is None:
            continue
        if not closed:
            return path
        path = to_closed(adj, path, rng)
        if path:
            return path


def verify(adj, path, closed):
    """Cek Hamilton path/cycle: semua vertex tepat sekali & tiap langkah adalah edge."""
    ok = len(path) == len(adj) and set(path) == set(adj)
    ok = ok and all(path[i + 1] in adj[path[i]] for i in range(len(path) - 1))
    if closed:
        ok = ok and path[0] in adj[path[-1]]
    return ok


# --------------------------------------------------------------------------
# 3. Tampilan
# --------------------------------------------------------------------------
def print_board(path):
    order = {pos: i + 1 for i, pos in enumerate(path)}
    print("     " + "  ".join(f"{chr(ord('a') + c):>2}" for c in range(N)))
    print("   +" + "-" * (4 * N - 1) + "+")
    for r in range(N):
        print(f" {N - r} | " + "  ".join(f"{order[(r, c)]:>2}" for c in range(N)) + " |")
    print("   +" + "-" * (4 * N - 1) + "+")


def plot_route(path, closed, filename):
    """Gambar rute kuda di atas papan catur -> PNG."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle
    except ImportError:
        print("(matplotlib belum terpasang -> pip install matplotlib, gambar dilewati)")
        return False

    fig, ax = plt.subplots(figsize=(7, 7))
    for r in range(N):
        for c in range(N):
            ax.add_patch(Rectangle((c, N - 1 - r), 1, 1, zorder=0,
                                   color="#f1d9b5" if (r + c) % 2 == 0 else "#b58863"))
    xs = [c + 0.5 for r, c in path]
    ys = [N - 1 - r + 0.5 for r, c in path]
    if closed:                                # tutup loop: ujung -> awal
        xs.append(xs[0])
        ys.append(ys[0])
    ax.plot(xs, ys, color="#1b2a49", lw=1.8, zorder=2)
    ax.plot(xs[0], ys[0], "o", color="#2e9e44", ms=14, zorder=3, label="Awal")
    ax.plot(xs[-2] if closed else xs[-1], ys[-2] if closed else ys[-1],
            "s", color="#d62828", ms=12, zorder=3,
            label="Akhir (menyerang petak awal)" if closed else "Akhir")
    for i, (r, c) in enumerate(path):
        ax.text(c + 0.5, N - 1 - r + 0.22, str(i + 1), ha="center", va="center",
                fontsize=7, color="white", zorder=4)
    ax.set_xlim(0, N)
    ax.set_ylim(0, N)
    ax.set_aspect("equal")
    ax.set_xticks([i + 0.5 for i in range(N)])
    ax.set_xticklabels([chr(ord("a") + i) for i in range(N)])
    ax.set_yticks([i + 0.5 for i in range(N)])
    ax.set_yticklabels([str(i + 1) for i in range(N)])
    ax.set_title(f"Knight's Tour 8x8 - {'closed' if closed else 'open'} tour")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.05), ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)
    return True


# --------------------------------------------------------------------------
# 4. Program utama: tanya posisi awal + jenis tour, sisanya otomatis
# --------------------------------------------------------------------------
def ask_start():
    while True:
        text = input("Posisi awal kuda (contoh: a1, e4, h8): ").strip().lower()
        m = re.fullmatch(r"([a-h])([1-8])", text)
        if m:
            return N - int(m.group(2)), ord(m.group(1)) - ord("a")
        print("  Posisi tidak valid. Gunakan huruf a-h dan angka 1-8.")


def ask_kind():
    while True:
        text = input("Jenis tour - open atau closed? (o/c): ").strip().lower()
        if text in ("o", "open"):
            return False
        if text in ("c", "closed", "close"):
            return True
        print("  Ketik o (open) atau c (closed).")


def main():
    print("=== THE KNIGHT'S TOUR 8x8 ===")
    adj = build_graph()
    start = ask_start()
    closed = ask_kind()

    path = solve(adj, start, closed)
    ok = verify(adj, path, closed)
    kind = "closed" if closed else "open"

    print(f"\nKnight graph: {len(adj)} vertex, {sum(map(len, adj.values())) // 2} edge")
    print(f"Mulai dari {name(start)}, {kind} tour "
          f"({'Hamilton cycle' if closed else 'Hamilton path'})\n")
    print_board(path)
    print("\nUrutan:", " -> ".join(name(p) for p in path))
    print(f"Berakhir di {name(path[-1])}"
          + (f", yang menyerang petak awal {name(path[0])}" if closed else ""))
    print("Verifikasi:", "BENAR" if ok else "SALAH")

    png = f"rute_{name(start)}_{kind}.png"
    if plot_route(path, closed, png):
        print(f"Gambar rute disimpan: {png}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")