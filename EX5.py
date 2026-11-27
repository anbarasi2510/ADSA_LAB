import heapq, random, time
INF = float("inf")
 
def bellman_ford(n, edges, src):
    d = [INF] * n; d[src] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if d[u] + w < d[v]: d[v] = d[u] + w; changed = True
        if not changed: break
    for u, v, w in edges:
        if d[u] + w < d[v]: return None            # negative cycle reachable
    return d
 
def dijkstra(n, adj, src):
    d = [INF] * n; d[src] = 0; pq = [(0, src)]
    while pq:
        du, u = heapq.heappop(pq)
        if du > d[u]: continue
        for v, w in adj[u]:
            if du + w < d[v]: d[v] = du + w; heapq.heappush(pq, (d[v], v))
    return d
 
def johnson(n, edges):
    q = n                                          # new vertex q
    aug = edges + [(q, v, 0) for v in range(n)]
    h = bellman_ford(n + 1, aug, q)
    if h is None: return None, None
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        wp = w + h[u] - h[v]                        # reweighted, always >= 0
        assert wp >= 0
        adj[u].append((v, wp))
    D = []
    for u in range(n):
        du = dijkstra(n, adj, u)
        D.append([du[v] - h[u] + h[v] if du[v] < INF else INF for v in range(n)])
    return D, h
 
def floyd_warshall(n, edges):
    D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges: D[u][v] = min(D[u][v], w)
    for k in range(n):
        Dk = D[k]
        for i in range(n):
            dik = D[i][k]
            if dik == INF: continue
            Di = D[i]
            for j in range(n):
                if dik + Dk[j] < Di[j]: Di[j] = dik + Dk[j]
    return D
 
 
if __name__ == "__main__":
    print("JOHNSON'S ALGORITHM - ALL PAIRS SHORTEST PATHS")
    print("=" * 62)
    n = 5
    edges = [(0,1,3),(0,2,8),(0,4,-4),(1,3,1),(1,4,7),(2,1,4),(3,0,2),(3,2,-5),(4,3,6)]
    D, h = johnson(n, edges)
    print("CLRS example graph (5 vertices, 9 edges, negative weights)")
    print("Potentials h(v):", h[:n])
    print("Distance matrix:")
    print("      " + "".join(f"{j:>6}" for j in range(n)))
    for i in range(n): print(f"{i:>4}  " + "".join(f"{x:>6}" for x in D[i]))
    neg = edges + [(4, 0, -10)]
    print("\nAdding edge 4->0 (w=-10):", "NEGATIVE CYCLE DETECTED" if johnson(n, neg)[0] is None else "ok")
 
    print("\nSparse random graphs (m = 4n), Johnson vs Floyd-Warshall")
    print(f"{'n':>5} | {'m':>6} | {'Johnson ms':>10} | {'Floyd ms':>9} | match")
    for n in (100, 200, 400):
        rnd = random.Random(n)
        pot = [rnd.randint(0, 30) for _ in range(n)]
        es = set()
        while len(es) < 4 * n:
            u, v = rnd.randrange(n), rnd.randrange(n)
            if u != v: es.add((u, v))
        edges = [(u, v, rnd.randint(0, 15) + pot[u] - pot[v]) for u, v in es]   # reduced cost >= 0 -> no neg cycle
        t0 = time.perf_counter(); DJ, _ = johnson(n, edges); tj = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter(); DF = floyd_warshall(n, edges); tf = (time.perf_counter() - t0) * 1000
        negs = sum(1 for e in edges if e[2] < 0)
        print(f"{n:>5} | {len(edges):>6} | {tj:>10.1f} | {tf:>9.1f} | {DJ == DF}  ({negs} negative edges)")
