import bisect, random
 
class Node:
    def __init__(self, leaf):
        self.leaf, self.keys, self.children, self.next = leaf, [], [], None  # children = RIDs for leaves
 
class BPlusTree:
    def __init__(self, order=4):
        self.order = order               # max children of an internal node
        self.max_keys = order - 1
        self.root = Node(True)
        self.node_reads = 0              # simulated page I/Os
 
    # ---------- search ----------
    def _leaf_for(self, key):
        n = self.root; self.node_reads += 1
        while not n.leaf:
            n = n.children[bisect.bisect_right(n.keys, key)]; self.node_reads += 1
        return n
 
    def search(self, key):
        leaf = self._leaf_for(key)
        i = bisect.bisect_left(leaf.keys, key)
        return leaf.children[i] if i < len(leaf.keys) and leaf.keys[i] == key else None
 
    def range_search(self, lo, hi):
        leaf, out = self._leaf_for(lo), []
        while leaf:
            for k, rid in zip(leaf.keys, leaf.children):
                if k > hi: return out
                if k >= lo: out.append((k, rid))
            leaf = leaf.next; self.node_reads += 1
        return out
 
    # ---------- insert ----------
    def insert(self, key, rid):
        split = self._insert(self.root, key, rid)
        if split:
            sep, right = split
            r = Node(False); r.keys = [sep]; r.children = [self.root, right]; self.root = r
 
    def _insert(self, n, key, rid):
        if n.leaf:
            i = bisect.bisect_left(n.keys, key)
            if i < len(n.keys) and n.keys[i] == key:
                n.children[i] = rid; return None
            n.keys.insert(i, key); n.children.insert(i, rid)
            if len(n.keys) <= self.max_keys: return None
            mid = len(n.keys) // 2
            r = Node(True); r.keys, r.children = n.keys[mid:], n.children[mid:]
            n.keys, n.children = n.keys[:mid], n.children[:mid]
            r.next, n.next = n.next, r
            return r.keys[0], r                      # copy-up
        i = bisect.bisect_right(n.keys, key)
        split = self._insert(n.children[i], key, rid)
        if not split: return None
        sep, right = split
        n.keys.insert(i, sep); n.children.insert(i + 1, right)
        if len(n.keys) <= self.max_keys: return None
        mid = len(n.keys) // 2
        r = Node(False); up = n.keys[mid]
        r.keys, r.children = n.keys[mid+1:], n.children[mid+1:]
        n.keys, n.children = n.keys[:mid], n.children[:mid+1]
        return up, r                                 # push-up
 
    # ---------- delete (lazy deletion: underfull leaves are tolerated, as in many DBMS) ----------
    def delete(self, key):
        leaf = self._leaf_for(key)
        i = bisect.bisect_left(leaf.keys, key)
        if i < len(leaf.keys) and leaf.keys[i] == key:
            leaf.keys.pop(i); leaf.children.pop(i); return True
        return False
 
    def stats(self):
        h, n = 0, self.root
        while True:
            h += 1
            if n.leaf: break
            n = n.children[0]
        cnt, leaves, stack = 0, 0, [self.root]
        while stack:
            x = stack.pop(); cnt += 1
            if x.leaf: leaves += 1
            else: stack.extend(x.children)
        return h, cnt, leaves
 
    def print_tree(self):
        level = [self.root]
        while level:
            print("   ", "  ".join(str(n.keys) for n in level))
            level = [] if level[0].leaf else [c for n in level for c in n.children]
 
if __name__ == "__main__":
    random.seed(7)
    depts = ["CSE", "ECE", "MECH", "CIVIL", "EEE"]
    table = {}                                       # heap file: RID -> record
    print("B+ TREE INDEX ON EMPLOYEE(emp_id)")
    print("=" * 60)
    demo = BPlusTree(order=4)
    for k in [10, 20, 5, 6, 12, 30, 7, 17, 3, 25, 28, 40]:
        demo.insert(k, f"RID{k}")
    print("Small tree (order 4) after 12 inserts:")
    demo.print_tree()
 
    N = 100_000
    ids = random.sample(range(100000, 999999), N)
    for rid, eid in enumerate(ids):
        table[rid] = (eid, f"Emp{rid}", random.choice(depts), random.randint(30000, 200000))
    print(f"\nBulk table: {N:,} employee records")
    print(f"{'Order':>6} | {'Height':>6} | {'Nodes':>7} | {'Leaves':>7} | {'I/O per lookup':>14}")
    for order in (4, 16, 64, 128):
        t = BPlusTree(order)
        for rid, eid in enumerate(ids): t.insert(eid, rid)
        t.node_reads = 0
        for eid in ids[:1000]: assert table[t.search(eid)][0] == eid
        h, c, l = t.stats()
        print(f"{order:>6} | {h:>6} | {c:>7} | {l:>7} | {t.node_reads/1000:>14.1f}")
 
    t = BPlusTree(64)
    for rid, eid in enumerate(ids): t.insert(eid, rid)
    q = ids[123]
    print(f"\nPoint query emp_id={q}: {table[t.search(q)]}")
    t.node_reads = 0
    res = t.range_search(500000, 501000)
    print(f"Range query 500000..501000 -> {len(res)} rows, pages read = {t.node_reads}")
    for k, rid in res[:3]: print("   ", table[rid])
    print(f"Full-scan equivalent would read {N:,} records")
    t.delete(q)
    print(f"After DELETE emp_id={q}: search ->", t.search(q))
