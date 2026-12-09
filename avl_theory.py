#!/usr/bin/env python3
"""
avl_theory.py - Q4 and Q10.

  python3 avl_theory.py nodel [h]     Q4: AVL tree of height h + value x whose deletion
                                       needs NO rebalancing (proof + machine check)
  python3 avl_theory.py paths n       Q10: longest / shortest root-to-leaf path for n nodes
  python3 avl_theory.py paths --h h   Q10: given height h: min/max nodes, shortest leaf depth
"""
import sys
import bst_avl as T

BAR = "=" * 66


def perfect(lo, hi):
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    n = T.Node(mid)
    n.left, n.right = perfect(lo, mid - 1), perfect(mid + 1, hi)
    T.fix(n)
    return n


def leaves(n, out):
    if n:
        if not n.left and not n.right:
            out.append(n.val)
        leaves(n.left, out)
        leaves(n.right, out)
    return out


def nodel(h):
    print(BAR)
    print("  Q4: AVL tree of height h where deleting x needs NO rebalancing")
    print(BAR)
    print("""
ANSWER (write this):
  Let T_h be the COMPLETE (perfect) binary search tree of height h:
  every internal node has exactly 2 children and all leaves are at depth h
  (2^(h+1) - 1 nodes). Every node has balance 0, so T_h is an AVL tree.
  Let x be ANY leaf of T_h (h >= 1).

  Why deleting x needs no rebalancing:
   - x is a leaf, so it is simply removed (no successor replacement).
   - Its parent p had two leaf children; after deletion p still has the
     sibling leaf, so height(p) stays 1 and balance(p) becomes +-1 (allowed).
   - Since height(p) did not change, no ancestor's height or balance
     changes. Every node keeps |balance| <= 1  ->  no rotation at all.
  (h = 0: the tree is the single node x; deleting it leaves the empty tree.)
""")
    hs = [h] if h is not None else range(0, 7)
    for hh in hs:
        root = perfect(1, 2 ** (hh + 1) - 1)
        for x in leaves(root, []):
            r = perfect(1, 2 ** (hh + 1) - 1)
            T.LOG.clear()
            r = T.delete(r, x, True, False)
            assert not any("rotation" in l for l in T.LOG)
            if r:
                T.check(r, True)
        if h is not None:
            print(f"Example, h = {hh}  (x = any leaf, e.g. {leaves(root, [])[0]}):")
            T.show(root, True)
    print(f"\n  [machine check: every leaf of the perfect tree deleted, 0 rotations, "
          f"h = {', '.join(map(str, hs))}]")


def nmin(h):
    a, b = 1, 2
    if h == 0:
        return 1
    for _ in range(h - 1):
        a, b = b, a + b + 1
    return b


def fib_tree(h, start=[0]):
    """Minimal AVL tree (Fibonacci tree) of height h, values in order."""
    if h < 0:
        return None
    left = fib_tree(h - 1, start)
    n = T.Node(None)
    start[0] += 1
    n.val = start[0]
    right = fib_tree(h - 2, start) if h >= 1 else None
    n.left, n.right = left, right
    T.fix(n)
    return n


def paths(n=None, h=None):
    print(BAR)
    print("  Q10: AVL longest / shortest root-to-leaf path")
    print(BAR)
    print("""
Facts (height = #edges on longest root-to-leaf path):
  N(h) = min #nodes of AVL tree of height h:
      N(0)=1, N(1)=2, N(h) = N(h-1) + N(h-2) + 1   (= Fib(h+3) - 1)
      -> height of AVL tree with n nodes <= ~1.44 log2(n+2)  = O(log n)
  Max nodes of height h: 2^(h+1) - 1  -> min height = floor(log2 n)
  Shortest root-to-leaf path S(h) in an AVL tree of height h:
      S(0)=0, S(1)=1, S(h) = 1 + S(h-2)   ->  S(h) = ceil(h/2)
      (the shorter child subtree has height >= h-2)
  So shortest path >= about half of the longest path.
""")
    print("   h :  N(h)=min nodes   max nodes   shortest leaf depth")
    for k in range(0, 13):
        print(f"  {k:2d} : {nmin(k):10d}   {2 ** (k + 1) - 1:10d}   {(k + 1) // 2:6d}")
    if n is not None:
        hmax = max(k for k in range(0, 64) if nmin(k) <= n)
        hmin = n.bit_length() - 1
        print(f"\nFor n = {n} nodes:")
        print(f"  LONGEST possible root-to-leaf path (max height) = {hmax} edges"
              f"   (largest h with N(h) <= {n}; N({hmax})={nmin(hmax)}, N({hmax + 1})={nmin(hmax + 1)})")
        print(f"  Shortest possible max-height (perfectly balanced) = floor(log2 {n}) = {hmin}")
        print(f"  SHORTEST root-to-leaf path in the tallest tree   = ceil({hmax}/2) = {(hmax + 1) // 2}")
        h = hmax if h is None else h
    if h is not None and h <= 5:
        print(f"\nMinimal (Fibonacci) AVL tree of height {h}  ({nmin(h)} nodes); "
              f"longest path {h}, shortest path {(h + 1) // 2}:")
        t = fib_tree(h, [0])
        T.check(t, True)
        T.show(t, True)
    elif h is not None:
        print(f"\nHeight {h}: min nodes {nmin(h)}, max nodes {2 ** (h + 1) - 1}, "
              f"shortest leaf depth {(h + 1) // 2}")


def main():
    a = sys.argv[1:]
    if not a:
        a = input("nodel [h]  |  paths n  |  paths --h h : ").split()
    if a[0] == "nodel":
        nodel(int(a[1]) if len(a) > 1 else None)
    elif "--h" in a:
        paths(h=int(a[a.index("--h") + 1]))
    else:
        paths(n=int(a[1]))


if __name__ == "__main__":
    main()
