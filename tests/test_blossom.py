import os, random, subprocess, sys, shutil
import networkx as nx

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXEC_DIR = os.path.join(ROOT, "execution")
sys.path.insert(0, EXEC_DIR)
from PyBlossom import max_matching

JAVA_DIR = EXEC_DIR
JAVA_CMD = None


def compile_java():
    global JAVA_CMD
    src = os.path.join(JAVA_DIR, "JavaBlossom.java")
    if shutil.which("javac"):
        subprocess.run(["javac", "-d", JAVA_DIR, src], check=True)
        JAVA_CMD = ["java", "-cp", JAVA_DIR, "JavaBlossom"]
    elif shutil.which("java"):
        JAVA_CMD = ["java", src]
    return JAVA_CMD is not None

def run_java(cases, mode="match"):
    inp = [str(len(cases))]
    for n, edges in cases:
        inp.append(f"{n} {len(edges)}")
        inp += [f"{u} {v}" for u, v in edges]
    r = subprocess.run(JAVA_CMD + [mode],
                       input="\n".join(inp), capture_output=True, text=True, check=True)
    return r.stdout.split("\n")[:len(cases)]

def reference_size(n, edges):
    G = nx.Graph(); G.add_nodes_from(range(n)); G.add_edges_from(edges)
    return len(nx.max_weight_matching(G, maxcardinality=True))

def check_valid(n, edges, matching):
    es = {frozenset(e) for e in edges if e[0] != e[1]}
    used = set()
    for u, v in matching:
        assert frozenset((u, v)) in es, f"ребра ({u},{v}) немає в графі"
        assert u not in used and v not in used, "вершина використана двічі"
        used.update((u, v))

def random_graph(rng):
    n = rng.randint(1, 30)
    p = rng.choice([0.05, 0.1, 0.2, 0.4, 0.7])
    return n, [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]

MANUAL = [
    (4, [(0, 1), (1, 2), (2, 0), (2, 3)], 2),
    (5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)], 2),
    (6, [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)], 3),
    (10, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 5), (1, 6), (2, 7), (3, 8), (4, 9),
          (5, 7), (7, 9), (9, 6), (6, 8), (8, 5)], 5),
    (3, [], 0),
    (4, [(0, 1), (0, 1), (1, 0), (2, 2), (2, 3)], 2),
]

def main():
    have_java = compile_java()
    if not have_java:
        raise SystemExit("Java не знайдена: встановіть JDK 11+ і додайте його в PATH")
    print("Java: доступна")

    for i, (n, edges, exp) in enumerate(MANUAL, 1):
        size, m = max_matching(n, edges)
        check_valid(n, edges, m)
        assert size == exp == reference_size(n, edges), (i, size, exp)
    print(f"Ручні приклади: {len(MANUAL)}/{len(MANUAL)} OK")

    rng = random.Random(2026)
    cases = [random_graph(rng) for _ in range(500)]
    for _ in range(100):
        n = rng.randint(30, 80)
        cases.append((n, [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 2.5 / n]))
    java_out = run_java(cases) if have_java else None
    for idx, (n, edges) in enumerate(cases):
        ref = reference_size(n, edges)
        size, m = max_matching(n, edges)
        check_valid(n, edges, m)
        assert size == ref, f"Python: тест {idx}: {size} != {ref}"
        if java_out:
            toks = list(map(int, java_out[idx].split()))
            jm = [(toks[1 + 2 * k], toks[2 + 2 * k]) for k in range(toks[0])]
            check_valid(n, edges, jm)
            assert toks[0] == ref, f"Java: тест {idx}: {toks[0]} != {ref}"
    print(f"Випадкові тести: {len(cases)}/{len(cases)} OK (Python{' + Java' if java_out else ''} == networkx)")

if __name__ == "__main__":
    main()
