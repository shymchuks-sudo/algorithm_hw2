import java.io.*;
import java.util.*;

public class JavaBlossom {
    private final int n;
    private final int[][] adj;
    private final int[] match, p, base, queue;
    private final boolean[] used, blossom;

    public JavaBlossom(int n, int[][] edges) {
        this.n = n;
        List<Set<Integer>> g = new ArrayList<>();
        for (int i = 0; i < n; i++) g.add(new TreeSet<>());
        for (int[] e : edges) if (e[0] != e[1]) { g.get(e[0]).add(e[1]); g.get(e[1]).add(e[0]); }
        adj = new int[n][];
        for (int i = 0; i < n; i++) {
            adj[i] = new int[g.get(i).size()];
            int k = 0;
            for (int x : g.get(i)) adj[i][k++] = x;
        }
        match = new int[n]; p = new int[n]; base = new int[n]; queue = new int[n];
        used = new boolean[n]; blossom = new boolean[n];
        Arrays.fill(match, -1);
    }

    private int lca(int a, int b) {
        boolean[] seen = new boolean[n];
        while (true) {
            a = base[a];
            seen[a] = true;
            if (match[a] == -1) break;
            a = p[match[a]];
        }
        while (true) {
            b = base[b];
            if (seen[b]) return b;
            b = p[match[b]];
        }
    }

    private void markPath(int v, int b, int child) {
        while (base[v] != b) {
            blossom[base[v]] = blossom[base[match[v]]] = true;
            p[v] = child;
            child = match[v];
            v = p[match[v]];
        }
    }

    private int findPath(int root) {
        Arrays.fill(used, false);
        Arrays.fill(p, -1);
        for (int i = 0; i < n; i++) base[i] = i;
        used[root] = true;
        int qh = 0, qt = 0;
        queue[qt++] = root;
        while (qh < qt) {
            int v = queue[qh++];
            for (int to : adj[v]) {
                if (base[v] == base[to] || match[v] == to) continue;
                if (to == root || (match[to] != -1 && p[match[to]] != -1)) {
                    int cur = lca(v, to);
                    Arrays.fill(blossom, false);
                    markPath(v, cur, to);
                    markPath(to, cur, v);
                    for (int i = 0; i < n; i++) {
                        if (blossom[base[i]]) {
                            base[i] = cur;
                            if (!used[i]) { used[i] = true; queue[qt++] = i; }
                        }
                    }
                } else if (p[to] == -1) {
                    p[to] = v;
                    if (match[to] == -1) return to;
                    int to2 = match[to];
                    used[to2] = true;
                    queue[qt++] = to2;
                }
            }
        }
        return -1;
    }

    public int[] solve() {
        for (int u = 0; u < n; u++) {
            if (match[u] == -1)
                for (int w : adj[u])
                    if (match[w] == -1) { match[u] = w; match[w] = u; break; }
        }
        for (int i = 0; i < n; i++) {
            if (match[i] == -1) {
                int v = findPath(i);
                while (v != -1) {
                    int pv = p[v], ppv = match[pv];
                    match[v] = pv; match[pv] = v;
                    v = ppv;
                }
            }
        }
        return match;
    }

    public static void main(String[] args) throws IOException {
        boolean bench = args.length > 0 && args[0].equals("bench");
        StreamTokenizer in = new StreamTokenizer(new BufferedInputStream(System.in));
        in.nextToken();
        int t = (int) in.nval;
        StringBuilder out = new StringBuilder();
        for (int tc = 0; tc < t; tc++) {
            in.nextToken(); int n = (int) in.nval;
            in.nextToken(); int m = (int) in.nval;
            int[][] edges = new int[m][2];
            for (int i = 0; i < m; i++) {
                in.nextToken(); edges[i][0] = (int) in.nval;
                in.nextToken(); edges[i][1] = (int) in.nval;
            }
            long t0 = System.nanoTime();
            int[] mt = new JavaBlossom(n, edges).solve();
            long dt = System.nanoTime() - t0;
            if (bench) { out.append(dt).append('\n'); continue; }
            int size = 0;
            StringBuilder sb = new StringBuilder();
            for (int u = 0; u < n; u++)
                if (mt[u] > u) { size++; sb.append(' ').append(u).append(' ').append(mt[u]); }
            out.append(size).append(sb).append('\n');
        }
        System.out.print(out);
    }
}
