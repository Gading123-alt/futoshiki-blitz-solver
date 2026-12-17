import os

# Precomputed per-N structures: peers (same row/column) for each cell.
_PEERS = {}
for _n in range(4, 9):
    _p = []
    for _r in range(_n):
        for _c in range(_n):
            _p.append(tuple(
                [_r * _n + _k for _k in range(_n) if _k != _c] +
                [_k * _n + _c for _k in range(_n) if _k != _r]))
    _PEERS[_n] = _p
# _ABOVE[v]: mask of values > v ; _BELOW[v]: mask of values < v (bit x = value x+1)
_ABOVE = [~((1 << v) - 1) for v in range(10)]
_BELOW = [(1 << (v - 1)) - 1 if v else 0 for v in range(10)]


class _Restart(Exception):
    pass


def solve_one(n, givens, ineqs):
    """givens: list of n*n ints (0 = empty). ineqs: list of (a, b) cell
    indices meaning value[a] < value[b]. Returns list of n*n values."""
    nn = n * n
    full = (1 << n) - 1
    dom = [full] * nn
    # gt[a]: cells that must be > a ; lt[a]: cells that must be < a
    gt = [[] for _ in range(nn)]
    lt = [[] for _ in range(nn)]
    deg = [0] * nn  # inequality degree, for MRV tie-breaking
    for a, b in ineqs:
        gt[a].append(b)
        lt[b].append(a)
        deg[a] += 1
        deg[b] += 1
    peers = _PEERS[n]
    above = _ABOVE
    below = _BELOW
    stack = []
    inq = bytearray(nn)
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)
            stack.append(i)
            inq[i] = 1
    for a, b in ineqs:
        if not inq[a]:
            stack.append(a)
            inq[a] = 1
        if not inq[b]:
            stack.append(b)
            inq[b] = 1

    def propagate(dom, stack, inq):
        while stack:
            i = stack.pop()
            inq[i] = 0
            d = dom[i]
            if not d:
                return False
            if d & (d - 1) == 0:  # singleton: remove from row/column peers
                nd_bit = ~d
                for p in peers[i]:
                    pd = dom[p]
                    if pd & d:
                        pd &= nd_bit
                        if not pd:
                            return False
                        dom[p] = pd
                        if not inq[p]:
                            stack.append(p)
                            inq[p] = 1
            # inequality bounds: cells > i must exceed min(i);
            # cells < i must stay below max(i)
            lo = (d & -d).bit_length()  # smallest value still possible
            if lo > 1:
                keep = above[lo]
                for p in gt[i]:
                    pd = dom[p]
                    npd = pd & keep
                    if npd != pd:
                        if not npd:
                            return False
                        dom[p] = npd
                        if not inq[p]:
                            stack.append(p)
                            inq[p] = 1
            hi = d.bit_length()  # largest value still possible
            if hi < n:
                keep = below[hi]
                for p in lt[i]:
                    pd = dom[p]
                    npd = pd & keep
                    if npd != pd:
                        if not npd:
                            return False
                        dom[p] = npd
                        if not inq[p]:
                            stack.append(p)
                            inq[p] = 1
        return True

    budget = [1200]  # search nodes before restarting with probing

    def search(dom, stack, inq):
        budget[0] -= 1
        if budget[0] < 0:
            raise _Restart
        if not propagate(dom, stack, inq):
            return None
        # MRV: branch on the open cell with fewest values left, breaking
        # ties toward the cell in the most inequalities (measured: this
        # cuts the search tree several-fold on few-givens/many-inequality
        # grids versus first-found ties).
        best = -1
        best_cnt = 99
        best_deg = -1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_cnt or (c == best_cnt and deg[i] > best_deg):
                best_cnt = c
                best_deg = deg[i]
                best = i
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            nq = bytearray(nn)
            nq[best] = 1
            r = search(nd, [best], nq)
            if r is not None:
                return r
        return None

    def probe(dom, stack, inq):
        """Singleton consistency: try every value of every open cell under
        propagation; a value that contradicts is ruled out, to a fixed
        point. Expensive, so only used when plain search explodes."""
        if not propagate(dom, stack, inq):
            return False
        for _ in range(3):
            changed = []
            for i in range(nn):
                d = dom[i]
                if d & (d - 1) == 0:
                    continue
                while d:
                    bit = d & -d
                    d ^= bit
                    nd = dom[:]
                    nd[i] = bit
                    nq = bytearray(nn)
                    nq[i] = 1
                    if not propagate(nd, [i], nq):
                        dom[i] &= ~bit
                        if not dom[i]:
                            return False
                        if i not in changed:
                            changed.append(i)
            if not changed:
                return True
            nq = bytearray(nn)
            for i in changed:
                nq[i] = 1
            if not propagate(dom, changed, nq):
                return False
        return True

    dom0 = dom[:]
    stack0 = stack[:]
    try:
        sol = search(dom, stack, inq)
    except _Restart:
        # Hard puzzle: pay for probing once, then search without a budget.
        budget[0] = 1 << 62
        inq = bytearray(nn)
        for i in stack0:
            inq[i] = 1
        probe(dom0, stack0, inq)
        sol = search(dom0, [], bytearray(nn))
    return [d.bit_length() for d in sol]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    if not names:
        # tolerate MAKEFUN_INPUT_DIR pointing at a parent of input/
        sub = os.path.join(in_dir, "input")
        names = [f for f in os.listdir(sub) if f.endswith(".in")]
        in_dir = sub
        out_dir = os.path.join(out_dir, "output")
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))
    pos = 1
    out = []
    append = out.append
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        nn = n * n
        givens = nums[pos:pos + nn]
        pos += nn
        ineqs = []
        for _ in range(k):
            ineqs.append((nums[pos] * n + nums[pos + 1],
                          nums[pos + 2] * n + nums[pos + 3]))
            pos += 4
        sol = solve_one(n, givens, ineqs)
        for r in range(n):
            append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(out) + "\n")


main()
