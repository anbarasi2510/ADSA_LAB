import random, time
 
def naive(A, B):
    n, m, p = len(A), len(B), len(B[0])
    Bt = list(zip(*B))                                   # transpose for row access
    return [[sum(a * b for a, b in zip(A[i], Bt[j])) for j in range(p)] for i in range(n)]
 
def add(A, B): return [[a + b for a, b in zip(r, s)] for r, s in zip(A, B)]
def sub(A, B): return [[a - b for a, b in zip(r, s)] for r, s in zip(A, B)]
 
def split(M):
    h = len(M) // 2
    return ([r[:h] for r in M[:h]], [r[h:] for r in M[:h]],
            [r[:h] for r in M[h:]], [r[h:] for r in M[h:]])
 
MULS = [0]
def strassen(A, B, cutoff):
    n = len(A)
    if n <= cutoff:
        MULS[0] += n ** 3
        return naive(A, B)
    A11, A12, A21, A22 = split(A); B11, B12, B21, B22 = split(B)
    M1 = strassen(add(A11, A22), add(B11, B22), cutoff)
    M2 = strassen(add(A21, A22), B11, cutoff)
    M3 = strassen(A11, sub(B12, B22), cutoff)
    M4 = strassen(A22, sub(B21, B11), cutoff)
    M5 = strassen(add(A11, A12), B22, cutoff)
    M6 = strassen(sub(A21, A11), add(B11, B12), cutoff)
    M7 = strassen(sub(A12, A22), add(B21, B22), cutoff)
    C11 = add(sub(add(M1, M4), M5), M7); C12 = add(M3, M5)
    C21 = add(M2, M4);                   C22 = add(sub(add(M1, M3), M2), M6)
    return [a + b for a, b in zip(C11, C12)] + [a + b for a, b in zip(C21, C22)]
 
def multiply(A, B, cutoff=64):
    """Pads arbitrary n x n inputs to the next power of two."""
    n = len(A); m = 1
    while m < n: m *= 2
    P = lambda M: [r + [0] * (m - n) for r in M] + [[0] * m for _ in range(m - n)]
    C = strassen(P(A), P(B), cutoff)
    return [r[:n] for r in C[:n]]
 
def rnd(n): return [[random.randint(-9, 9) for _ in range(n)] for _ in range(n)]
 
def timed(f):
    t = time.perf_counter(); r = f(); return r, (time.perf_counter() - t) * 1000
 
if __name__ == "__main__":
    random.seed(11)
    print("STRASSEN vs NAIVE MATRIX MULTIPLICATION")
    print("=" * 70)
    A, B = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    print("2x2 check  :", multiply(A, B, cutoff=1), "(expected [[19, 22], [43, 50]])")
    A, B = rnd(100), rnd(100)
    print("100x100 (padded to 128) correct:", multiply(A, B) == naive(A, B))
 
    print("\nCut-off tuning for n = 256")
    A, B = rnd(256), rnd(256)
    ref, tn = timed(lambda: naive(A, B))
    for c in (16, 32, 64, 128):
        MULS[0] = 0
        C, ts = timed(lambda: strassen(A, B, c))
        assert C == ref
        print(f"   cutoff={c:<4} time={ts:8.1f} ms   scalar mults={MULS[0]:>10,}  (naive {256**3:,})")
 
    print(f"\n{'n':>5} | {'Naive ms':>9} | {'Strassen ms':>11} | {'Speed-up':>8} | {'Mult. ratio':>11}")
    for n in (64, 128, 256, 512):
        A, B = rnd(n), rnd(n)
        R1, t1 = timed(lambda: naive(A, B))
        MULS[0] = 0
        R2, t2 = timed(lambda: strassen(A, B, 64))
        assert R1 == R2
        print(f"{n:>5} | {t1:>9.1f} | {t2:>11.1f} | {t1/t2:>8.2f} | {MULS[0]/n**3:>11.3f}")
    print("Theoretical: naive O(n^3)  vs  Strassen O(n^2.807)")
