import random, time, sys
 
sys.setrecursionlimit(10000)
 
# ---------------- Skip List ----------------
class SLNode:
    __slots__ = ("key", "val", "fwd")
    def __init__(self, key, val, lvl):
        self.key, self.val, self.fwd = key, val, [None] * (lvl + 1)
 
class SkipList:
    def __init__(self, max_level=20, p=0.5):
        self.MAX, self.p, self.level = max_level, p, 0
        self.head = SLNode(None, None, max_level)
        self.size, self.cmp = 0, 0          # cmp counts key comparisons
 
    def _rand_level(self):
        lvl = 0
        while random.random() < self.p and lvl < self.MAX:
            lvl += 1
        return lvl
 
    def _find_update(self, key):
        upd, x = [None] * (self.MAX + 1), self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] is not None and x.fwd[i].key < key:
                self.cmp += 1
                x = x.fwd[i]
            self.cmp += 1
            upd[i] = x
        return upd, x.fwd[0]
 
    def insert(self, key, val):
        upd, x = self._find_update(key)
        if x is not None and x.key == key:
            x.val = val; return
        lvl = self._rand_level()
        if lvl > self.level:
            for i in range(self.level + 1, lvl + 1):
                upd[i] = self.head
            self.level = lvl
        n = SLNode(key, val, lvl)
        for i in range(lvl + 1):
            n.fwd[i], upd[i].fwd[i] = upd[i].fwd[i], n
        self.size += 1
 
    def search(self, key):
        x = self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] is not None and x.fwd[i].key < key:
                self.cmp += 1
                x = x.fwd[i]
            self.cmp += 1
        x = x.fwd[0]
        return x.val if x is not None and x.key == key else None
 
    def delete(self, key):
        upd, x = self._find_update(key)
        if x is None or x.key != key:
            return False
        for i in range(self.level + 1):
            if upd[i].fwd[i] is not x:
                break
            upd[i].fwd[i] = x.fwd[i]
        while self.level > 0 and self.head.fwd[self.level] is None:
            self.level -= 1
        self.size -= 1
        return True
 
    def range_query(self, lo, hi):
        x = self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] is not None and x.fwd[i].key < lo:
                x = x.fwd[i]
        x, out = x.fwd[0], []
        while x is not None and x.key <= hi:
            out.append(x.key); x = x.fwd[0]
        return out
 
# ---------------- AVL Tree ----------------
class AVLNode:
    __slots__ = ("key", "val", "left", "right", "h")
    def __init__(self, key, val):
        self.key, self.val, self.left, self.right, self.h = key, val, None, None, 1
 
def h(n): return n.h if n else 0
def upd_h(n): n.h = 1 + max(h(n.left), h(n.right))
def bal(n): return h(n.left) - h(n.right)
 
def rot_r(z):
    y = z.left; z.left = y.right; y.right = z; upd_h(z); upd_h(y); return y
def rot_l(z):
    y = z.right; z.right = y.left; y.left = z; upd_h(z); upd_h(y); return y
 
def rebalance(n):
    upd_h(n); b = bal(n)
    if b > 1:
        if bal(n.left) < 0: n.left = rot_l(n.left)
        return rot_r(n)
    if b < -1:
        if bal(n.right) > 0: n.right = rot_r(n.right)
        return rot_l(n)
    return n
 
class AVL:
    def __init__(self): self.root, self.cmp = None, 0
    def insert(self, key, val): self.root = self._ins(self.root, key, val)
    def _ins(self, n, key, val):
        if n is None: return AVLNode(key, val)
        self.cmp += 1
        if key < n.key: n.left = self._ins(n.left, key, val)
        elif key > n.key: n.right = self._ins(n.right, key, val)
        else: n.val = val; return n
        return rebalance(n)
    def search(self, key):
        n = self.root
        while n:
            self.cmp += 1
            if key == n.key: return n.val
            n = n.left if key < n.key else n.right
        return None
    def delete(self, key): self.root = self._del(self.root, key)
    def _del(self, n, key):
        if n is None: return None
        self.cmp += 1
        if key < n.key: n.left = self._del(n.left, key)
        elif key > n.key: n.right = self._del(n.right, key)
        else:
            if not n.left or not n.right: return n.left or n.right
            s = n.right
            while s.left: s = s.left
            n.key, n.val = s.key, s.val
            n.right = self._del(n.right, s.key)
        return rebalance(n)
 
def timeit(fn, keys):
    t = time.perf_counter()
    for k in keys: fn(k)
    return (time.perf_counter() - t) * 1000
 
if __name__ == "__main__":
    random.seed(42)
    print("SKIP LIST vs AVL TREE - ordered index benchmark")
    print("=" * 74)
    print(f"{'N':>7} | {'Op':<7} | {'SkipList ms':>11} | {'AVL ms':>9} | {'SL cmp/op':>9} | {'AVL cmp/op':>10}")
    print("-" * 74)
    for N in (10_000, 50_000, 100_000):
        keys = random.sample(range(1, 10 * N), N)
        probe = random.sample(keys, N // 2)
        sl, avl = SkipList(), AVL()
        for op, sl_fn, avl_fn, data in (
            ("insert", lambda k: sl.insert(k, k), lambda k: avl.insert(k, k), keys),
            ("search", sl.search, avl.search, probe),
            ("delete", sl.delete, avl.delete, probe)):
            sl.cmp = avl.cmp = 0
            ts, ta = timeit(sl_fn, data), timeit(avl_fn, data)
            print(f"{N:>7} | {op:<7} | {ts:>11.1f} | {ta:>9.1f} | {sl.cmp/len(data):>9.1f} | {avl.cmp/len(data):>10.1f}")
        print("-" * 74)
    sl = SkipList()
    for k in random.sample(range(1, 1000), 200): sl.insert(k, k)
    print("Skip list levels used :", sl.level + 1)
    print("Range query [100,160] :", sl.range_query(100, 160))
