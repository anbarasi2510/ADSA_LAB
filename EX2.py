import time, sys, tracemalloc, random
from array import array
import numpy as np
 
def best_of(fn, r=3):
    best = float("inf")
    for _ in range(r):
        t = time.perf_counter(); fn(); best = min(best, time.perf_counter() - t)
    return best * 1000
 
# 1. Row-major vs column-major traversal of a C-ordered matrix
def traversal_test(n=4096):
    A = np.random.rand(n, n)                       # contiguous row-major (C order)
    row = best_of(lambda: [A[i, :].sum() for i in range(n)])
    col = best_of(lambda: [A[:, j].sum() for j in range(n)])
    return row, col
 
# 2. Naive vs cache-blocked (tiled) matrix transpose
def transpose_naive(A, B):
    n = A.shape[0]
    for i in range(n):
        B[:, i] = A[i, :]                          # strided writes: one per cache line
 
def transpose_blocked(A, B, bs):
    n = A.shape[0]
    for i in range(0, n, bs):
        for j in range(0, n, bs):
            B[j:j+bs, i:i+bs] = A[i:i+bs, j:j+bs].T   # tile fits in L1/L2
 
# 3. Array-of-Structures (Python objects) vs Structure-of-Arrays (packed arrays)
class Reading:
    __slots__ = ("sensor_id", "temp", "humidity")
    def __init__(self, s, t, h): self.sensor_id, self.temp, self.humidity = s, t, h
 
def footprint(build):
    tracemalloc.start(); obj = build(); cur, _ = tracemalloc.get_traced_memory(); tracemalloc.stop()
    return obj, cur / 1024 / 1024
 
# 4. Pointer-chasing linked list vs contiguous array scan
class LNode:
    __slots__ = ("v", "nxt")
    def __init__(self, v, nxt): self.v, self.nxt = v, nxt
 
if __name__ == "__main__":
    np.random.seed(1); random.seed(1)
    print("CACHE-AWARE DATA STRUCTURES - locality and memory analysis")
    print("=" * 66)
    r, c = traversal_test()
    print("[1] 4096x4096 float64 matrix (128 MB), C-order")
    print(f"    Row-wise traversal    : {r:8.1f} ms")
    print(f"    Column-wise traversal : {c:8.1f} ms   (slowdown x{c/r:.2f})")
 
    n = 4096
    A = np.random.rand(n, n); B = np.empty_like(A)
    print(f"\n[2] Matrix transpose {n}x{n}")
    tn = best_of(lambda: transpose_naive(A, B), 2)
    print(f"    Naive (row->column)   : {tn:8.1f} ms")
    for bs in (16, 64, 256):
        tb = best_of(lambda: transpose_blocked(A, B, bs), 2)
        print(f"    Blocked (tile={bs:>3})  : {tb:8.1f} ms   speed-up x{tn/tb:.2f}")
    assert np.array_equal(B, A.T)
 
    N = 500_000
    print(f"\n[3] {N:,} sensor readings: AoS vs SoA")
    aos, m_aos = footprint(lambda: [Reading(i, random.uniform(20, 40), random.uniform(30, 90)) for i in range(N)])
    soa, m_soa = footprint(lambda: (array('i', range(N)), array('d', (r.temp for r in aos)), array('d', (r.humidity for r in aos))))
    t_aos = best_of(lambda: sum(r.temp for r in aos))
    temps = np.frombuffer(soa[1], dtype=np.float64)
    t_soa = best_of(lambda: temps.sum())
    print(f"    AoS (objects) memory  : {m_aos:8.2f} MB   avg-temp scan {t_aos:7.2f} ms")
    print(f"    SoA (packed)  memory  : {m_soa:8.2f} MB   avg-temp scan {t_soa:7.2f} ms")
    print(f"    Memory saving         : {100*(1-m_soa/m_aos):.1f} %")
 
    M = 1_000_000
    perm = list(range(M)); random.shuffle(perm)
    nodes = [LNode(i, None) for i in range(M)]
    for a, b in zip(perm, perm[1:]): nodes[a].nxt = nodes[b]
    head = nodes[perm[0]]
    def walk():
        s, x = 0, head
        while x: s += x.v; x = x.nxt
        return s
    arr = np.arange(M, dtype=np.int64)
    print(f"\n[4] Sum of {M:,} integers")
    print(f"    Linked list (random addresses) : {best_of(walk):8.1f} ms")
    print(f"    Contiguous int64 array         : {best_of(lambda: arr.sum()):8.2f} ms")
    print(f"    Bytes/element  list node={sys.getsizeof(nodes[0])}+int  array={arr.itemsize}")
