"""Порівняння часу роботи: Python, Java, networkx (різні n та щільності).
Результати пишуться в папку results/: results.csv, results.md, benchmark.png."""
import os, random, sys, time
import networkx as nx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "execution"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PyBlossom import max_matching
from test_blossom import compile_java, run_java

RESULTS = os.path.join(ROOT, "results")
os.makedirs(RESULTS, exist_ok=True)

SIZES = [50, 100, 200, 400]
DENSITIES = [0.02, 0.1, 0.5]
REPS = 5          # повтори для Python і networkx (береться мінімум)
JAVA_REPS = 15    # повтори в одній JVM: перші прогрівають JIT, береться мінімум


def gen(n, p, rng):
    return n, [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def best_time(f):
    best = float("inf")
    for _ in range(REPS):
        t = time.perf_counter(); f(); best = min(best, time.perf_counter() - t)
    return best * 1000  # мс


def main():
    if not compile_java():
        raise SystemExit("Java не знайдена")
    rng = random.Random(1)
    rows = []
    for p in DENSITIES:
        for n in SIZES:
            n, edges = gen(n, p, rng)
            G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
            t_py = best_time(lambda: max_matching(n, edges))
            t_nx = best_time(lambda: nx.max_weight_matching(G, maxcardinality=True))
            t_java = min(int(x) for x in run_java([(n, edges)] * JAVA_REPS, "bench")) / 1e6
            rows.append((p, n, len(edges), t_py, t_java, t_nx))
            print(rows[-1], flush=True)

    with open(os.path.join(RESULTS, "results.csv"), "w") as f:
        f.write("density,n,m,python_ms,java_ms,networkx_ms\n")
        for p, n, m, a, b, c in rows:
            f.write(f"{p},{n},{m},{a:.3f},{b:.3f},{c:.3f}\n")
    with open(os.path.join(RESULTS, "results.md"), "w", encoding="utf-8") as f:
        f.write("| p | n | m | Python, мс | Java, мс | networkx, мс |\n|---|---|---|---|---|---|\n")
        for p, n, m, a, b, c in rows:
            f.write(f"| {p} | {n} | {m} | {a:.2f} | {b:.2f} | {c:.2f} |\n")

    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(DENSITIES), figsize=(5 * len(DENSITIES), 4))
    for ax, p in zip(axs, DENSITIES):
        rs = [r for r in rows if r[0] == p]
        ax.plot([r[1] for r in rs], [r[3] for r in rs], "o-", label="Python")
        ax.plot([r[1] for r in rs], [r[4] for r in rs], "s-", label="Java")
        ax.plot([r[1] for r in rs], [r[5] for r in rs], "^-", label="networkx")
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_title(f"щільність p={p}")
        ax.set_xlabel("n"); ax.set_ylabel("час, мс"); ax.grid(True, which="both", alpha=.3); ax.legend()
    plt.tight_layout(); plt.savefig(os.path.join(RESULTS, "benchmark.png"), dpi=130)
    print("Збережено в", RESULTS)


if __name__ == "__main__":
    main()
