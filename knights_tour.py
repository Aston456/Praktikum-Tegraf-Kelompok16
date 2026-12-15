import random
import re

DEFAULT_N = 8
MIN_N, MAX_N = 5, 20          # papan < 5x5 tidak punya tour sama sekali
MOVES = [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
         (1, -2), (1, 2), (2, -1), (2, 1)]


# --------------------------------------------------------------------------
# 1. Knight graph: tiap petak (baris, kolom) -> daftar petak tujuan kuda
# --------------------------------------------------------------------------
def build_graph(n):
    adj = {}
    for r in range(n):
        for c in range(n):
            adj[(r, c)] = [(r + dr, c + dc) for dr, dc in MOVES
                           if 0 <= r + dr < n and 0 <= c + dc < n]
    return adj


def name(pos, n):
    """(baris, kolom) -> notasi catur, mis. (7, 0) pada n=8 -> 'a1'."""
    return f"{chr(ord('a') + pos[1])}{n - pos[0]}"


def closed_possible(n):
    """Hamilton cycle pada knight graph hanya ada untuk N genap dan N >= 6."""
    return n >= 6 and n % 2 == 0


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


def solve(adj, start, closed, max_attempts=3000):
    rng = random.Random(2024)
    for _ in range(max_attempts):
        path = warnsdorff(adj, start, rng)
        if path is None:
            continue
        if not closed:
            return path
        path = to_closed(adj, path, rng)
        if path:
            return path
    return None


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
def print_board(path, n):
    w = len(str(n * n))
    order = {pos: i + 1 for i, pos in enumerate(path)}
    line = "   +" + "-" * ((w + 1) * n + 1) + "+"
    print("     " + " ".join(chr(ord('a') + c).rjust(w) for c in range(n)))
    print(line)
    for r in range(n):
        print(f"{str(n - r).rjust(2)} | "
              + " ".join(str(order[(r, c)]).rjust(w) for c in range(n)) + " |")
    print(line)


def plot_route(path, n, closed, filename):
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
    for r in range(n):
        for c in range(n):
            ax.add_patch(Rectangle((c, n - 1 - r), 1, 1, zorder=0,
                                   color="#f1d9b5" if (r + c) % 2 == 0 else "#b58863"))
    xs = [c + 0.5 for r, c in path]
    ys = [n - 1 - r + 0.5 for r, c in path]
    if closed:                                # tutup loop: ujung -> awal
        xs.append(xs[0])
        ys.append(ys[0])
    ax.plot(xs, ys, color="#1b2a49", lw=1.8 if n <= 12 else 1.0, zorder=2)
    ax.plot(xs[0], ys[0], "o", color="#2e9e44", ms=14, zorder=3, label="Awal")
    ax.plot(xs[-2] if closed else xs[-1], ys[-2] if closed else ys[-1],
            "s", color="#d62828", ms=12, zorder=3,
            label="Akhir (menyerang petak awal)" if closed else "Akhir")
    if n <= 12:                               # nomor langkah hanya jika papan tidak terlalu padat
        for i, (r, c) in enumerate(path):
            ax.text(c + 0.5, n - 1 - r + 0.22, str(i + 1), ha="center", va="center",
                    fontsize=7, color="white", zorder=4)
    ax.set_xlim(0, n)
    ax.set_ylim(0, n)
    ax.set_aspect("equal")
    ax.set_xticks([i + 0.5 for i in range(n)])
    ax.set_xticklabels([chr(ord("a") + i) for i in range(n)])
    ax.set_yticks([i + 0.5 for i in range(n)])
    ax.set_yticklabels([str(i + 1) for i in range(n)])
    ax.set_title(f"Knight's Tour {n}x{n} - {'closed' if closed else 'open'} tour")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.05), ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)
    return True


# --------------------------------------------------------------------------
# 4. Program utama: tanya ukuran, posisi awal, jenis tour; sisanya otomatis
# --------------------------------------------------------------------------
def ask_size():
    while True:
        text = input(f"Ukuran papan N ({MIN_N}-{MAX_N}, Enter = {DEFAULT_N}): ").strip()
        if text == "":
            return DEFAULT_N
        if text.isdigit() and MIN_N <= int(text) <= MAX_N:
            return int(text)
        print(f"  Masukkan angka {MIN_N} sampai {MAX_N} (papan di bawah 5x5 tidak punya tour).")


def ask_start(n):
    last = chr(ord("a") + n - 1)
    while True:
        text = input(f"Posisi awal kuda (a1 sampai {last}{n}, contoh: e4): ").strip().lower()
        m = re.fullmatch(r"([a-z])(\d+)", text)
        if m:
            r, c = n - int(m.group(2)), ord(m.group(1)) - ord("a")
            if 0 <= r < n and 0 <= c < n:
                return r, c
        print(f"  Posisi tidak valid. Gunakan huruf a-{last} dan angka 1-{n}.")


def ask_kind(n):
    while True:
        text = input("Jenis tour - open atau closed? (o/c): ").strip().lower()
        if text in ("o", "open"):
            return False
        if text in ("c", "closed", "close"):
            if closed_possible(n):
                return True
            print(f"  Closed tour tidak ada untuk papan {n}x{n} "
                  "(hanya untuk N genap >= 6). Pilih open.")
        else:
            print("  Ketik o (open) atau c (closed).")


def main():
    print("=== THE KNIGHT'S TOUR ===")
    n = ask_size()
    adj = build_graph(n)
    start = ask_start(n)
    closed = ask_kind(n)

    path = solve(adj, start, closed)
    if path is None:
        print("Tidak ditemukan tour. Coba posisi awal lain.")
        return
    ok = verify(adj, path, closed)
    kind = "closed" if closed else "open"

    print(f"\nKnight graph {n}x{n}: {len(adj)} vertex, "
          f"{sum(map(len, adj.values())) // 2} edge")
    print(f"Mulai dari {name(start, n)}, {kind} tour "
          f"({'Hamilton cycle' if closed else 'Hamilton path'})\n")
    print_board(path, n)
    if n <= 10:
        print("\nUrutan:", " -> ".join(name(p, n) for p in path))
    print(f"Berakhir di {name(path[-1], n)}"
          + (f", yang menyerang petak awal {name(path[0], n)}" if closed else ""))
    print("Verifikasi:", "BENAR" if ok else "SALAH")

    png = f"rute_{n}x{n}_{name(start, n)}_{kind}.png"
    if plot_route(path, n, closed, png):
        print(f"Gambar rute disimpan: {png}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan.")
