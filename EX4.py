import random, time
 
class STNode:
    __slots__ = ("children", "start", "end", "link", "idx")
    def __init__(self, start, end):
        self.children, self.start, self.end, self.link, self.idx = {}, start, end, None, -1
 
class SuffixTree:
    def __init__(self, text):
        self.t = text + "$"
        self.n = len(self.t)
        self.leaf_end = [-1]                   # shared global end for all leaves
        self.root = STNode(-1, [-1])
        self.root.link = self.root
        self._build()
        self._label_leaves(self.root, 0)
 
    def _len(self, nd):
        return nd.end[0] - nd.start + 1
 
    def _build(self):
        t, root = self.t, self.root
        act_node, act_edge, act_len, remainder = root, -1, 0, 0
        for i in range(self.n):
            self.leaf_end[0] = i                         # rule 1: extend all leaves
            remainder += 1
            last_new = None
            while remainder > 0:
                if act_len == 0: act_edge = i
                c = t[act_edge]
                if c not in act_node.children:           # rule 2: new leaf
                    act_node.children[c] = STNode(i, self.leaf_end)
                    if last_new: last_new.link = act_node; last_new = None
                else:
                    nxt = act_node.children[c]
                    el = self._len(nxt)
                    if act_len >= el:                    # skip/count trick
                        act_edge += el; act_len -= el; act_node = nxt; continue
                    if t[nxt.start + act_len] == t[i]:   # rule 3: already present
                        if last_new and act_node is not root:
                            last_new.link = act_node; last_new = None
                        act_len += 1
                        break
                    split = STNode(nxt.start, [nxt.start + act_len - 1])   # split edge
                    act_node.children[c] = split
                    split.children[t[i]] = STNode(i, self.leaf_end)
                    nxt.start += act_len
                    split.children[t[nxt.start]] = nxt
                    split.link = root
                    if last_new: last_new.link = split
                    last_new = split
                remainder -= 1
                if act_node is root and act_len > 0:
                    act_len -= 1; act_edge = i - remainder + 1
                elif act_node is not root:
                    act_node = act_node.link
 
    def _label_leaves(self, root, depth0):
        stack = [(root, depth0)]
        while stack:
            nd, d = stack.pop()
            if not nd.children:
                nd.idx = self.n - d
            for ch in nd.children.values():
                stack.append((ch, d + self._len(ch)))
 
    def find_all(self, pat):
        nd, i = self.root, 0
        while i < len(pat):
            ch = nd.children.get(pat[i])
            if ch is None: return []
            j = ch.start
            while j <= ch.end[0] and i < len(pat):
                if self.t[j] != pat[i]: return []
                i += 1; j += 1
            nd = ch
        res, stack = [], [nd]
        while stack:
            x = stack.pop()
            if not x.children: res.append(x.idx)
            stack.extend(x.children.values())
        return sorted(res)
 
    def longest_repeat(self):
        best, stack = (0, 0), [(self.root, 0)]
        while stack:
            nd, d = stack.pop()
            if nd.children and d > best[0] and nd is not self.root:
                best = (d, nd.end[0] - d + 1)
            for ch in nd.children.values():
                if ch.children: stack.append((ch, d + self._len(ch)))
        return self.t[best[1]:best[1] + best[0]]
 
def naive_find(text, pat):
    return [i for i in range(len(text) - len(pat) + 1) if text[i:i+len(pat)] == pat]
 
if __name__ == "__main__":
    random.seed(3)
    print("SUFFIX TREE (UKKONEN) - DNA SEQUENCE MATCHING")
    print("=" * 62)
    small = "ATGCGATACGCTTGAGGCTATGCGATACG"
    st = SuffixTree(small)
    print("Genome   :", small)
    for motif in ["ATGCG", "GATAC", "TTGA", "CCCC"]:
        print(f"Motif {motif:<6}-> positions {st.find_all(motif)}")
    print("Longest repeated substring:", st.longest_repeat())
 
    print("\nScalability on synthetic genome (A,C,G,T uniform)")
    print(f"{'Length':>9} | {'Build ms':>9} | {'Query ms (100 motifs)':>21} | {'Naive ms':>9}")
    for L in (10_000, 50_000, 200_000):
        g = "".join(random.choice("ACGT") for _ in range(L))
        t0 = time.perf_counter(); tree = SuffixTree(g); tb = (time.perf_counter() - t0) * 1000
        motifs = [g[p:p+12] for p in random.sample(range(L - 12), 100)]
        t0 = time.perf_counter(); r1 = [tree.find_all(m) for m in motifs]; tq = (time.perf_counter() - t0) * 1000
        t0 = time.perf_counter(); r2 = [naive_find(g, m) for m in motifs]; tn = (time.perf_counter() - t0) * 1000
        assert r1 == r2
        print(f"{L:>9,} | {tb:>9.1f} | {tq:>21.2f} | {tn:>9.1f}")
    print("All suffix-tree results verified against naive scan.")
