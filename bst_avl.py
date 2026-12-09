#!/usr/bin/env python3
"""
bst_avl.py - Q6: BST and AVL insert/delete, tree drawn after EVERY step,
every rotation named (type + node it is applied at).

Run:
  python3 bst_avl.py                                   (interactive)
  python3 bst_avl.py --mode both --insert "5 6 7 8 9 1 2 3 4 0" --delete "6 2 8 4"
  python3 bst_avl.py --mode bst --insert "..." --delete "5 4 6 1" --pred
  python3 bst_avl.py --mode both --insert "..." --delete "..." --both-conventions

Two-child delete: default = replace with in-order SUCCESSOR (min of right subtree).
--pred = in-order PREDECESSOR (max of left subtree).
"""
import argparse
import re
import sys

BAR = "=" * 66


class Node:
    __slots__ = ("val", "left", "right", "h")

    def __init__(self, val):
        self.val, self.left, self.right, self.h = val, None, None, 0


def ht(n):
    return n.h if n else -1


def fix(n):
    n.h = 1 + max(ht(n.left), ht(n.right))


def bal(n):
    return ht(n.left) - ht(n.right)


# ---------------------------------------------------------------- drawing
def draw(root):
    """Return list of lines with an ASCII drawing of the tree."""
    if root is None:
        return ["  (empty tree)"]

    def rec(n):
        s = str(n.val)
        if not n.left and not n.right:
            return [s], len(s), len(s) // 2
        if n.left and not n.right:
            L, lw, lm = rec(n.left)
            first = " " * (lm + 1) + "_" * (lw - lm - 1) + s
            second = " " * lm + "/" + " " * (lw - lm - 1 + len(s))
            return [first, second] + [l + " " * len(s) for l in L], lw + len(s), lw + len(s) // 2
        if n.right and not n.left:
            R, rw, rm = rec(n.right)
            first = s + "_" * rm + " " * (rw - rm)
            second = " " * (len(s) + rm) + "\\" + " " * (rw - rm - 1)
            return [first, second] + [" " * len(s) + r for r in R], rw + len(s), len(s) // 2
        L, lw, lm = rec(n.left)
        R, rw, rm = rec(n.right)
        first = " " * (lm + 1) + "_" * (lw - lm - 1) + s + "_" * rm + " " * (rw - rm)
        second = " " * lm + "/" + " " * (lw - lm - 1 + len(s) + rm) + "\\" + " " * (rw - rm - 1)
        if len(L) < len(R):
            L += [" " * lw] * (len(R) - len(L))
        else:
            R += [" " * rw] * (len(L) - len(R))
        return [first, second] + [a + " " * len(s) + b for a, b in zip(L, R)], lw + rw + len(s), lw + len(s) // 2

    lines, _, _ = rec(root)
    return ["    " + l.rstrip() for l in lines]


def paren(n):
    if n is None:
        return "-"
    if not n.left and not n.right:
        return str(n.val)
    return f"{n.val}({paren(n.left)},{paren(n.right)})"


def show(root, avl):
    for l in draw(root):
        print(l)
    print("    form:", paren(root))
    if avl and root:
        bals = []

        def walk(n):
            if n:
                walk(n.left)
                bals.append(f"{n.val}:{bal(n):+d}")
                walk(n.right)
        walk(root)
        print("    balances (left h - right h):", "  ".join(bals))


# ---------------------------------------------------------------- rotations
LOG = []


def rot_right(y):
    x = y.left
    y.left, x.right = x.right, y
    fix(y)
    fix(x)
    return x


def rot_left(x):
    y = x.right
    x.right, y.left = y.left, x
    fix(x)
    fix(y)
    return y


def rebalance(n):
    fix(n)
    b = bal(n)
    if b > 1:
        if bal(n.left) >= 0:
            LOG.append(f"LL case at {n.val}: SINGLE RIGHT rotation at {n.val} "
                       f"({n.left.val} becomes subtree root)")
            return rot_right(n)
        LOG.append(f"LR case at {n.val}: DOUBLE rotation = left rotation at {n.left.val}, "
                   f"then right rotation at {n.val} ({n.left.right.val} becomes subtree root)")
        n.left = rot_left(n.left)
        return rot_right(n)
    if b < -1:
        if bal(n.right) <= 0:
            LOG.append(f"RR case at {n.val}: SINGLE LEFT rotation at {n.val} "
                       f"({n.right.val} becomes subtree root)")
            return rot_left(n)
        LOG.append(f"RL case at {n.val}: DOUBLE rotation = right rotation at {n.right.val}, "
                   f"then left rotation at {n.val} ({n.right.left.val} becomes subtree root)")
        n.right = rot_right(n.right)
        return rot_left(n)
    return n


# ---------------------------------------------------------------- operations
def insert(n, v, avl):
    if n is None:
        return Node(v)
    if v < n.val:
        n.left = insert(n.left, v, avl)
    elif v > n.val:
        n.right = insert(n.right, v, avl)
    else:
        LOG.append(f"{v} already present - nothing inserted")
        return n
    return rebalance(n) if avl else (fix(n) or n)


def delete(n, v, avl, pred):
    if n is None:
        LOG.append(f"{v} not in tree - nothing deleted")
        return None
    if v < n.val:
        n.left = delete(n.left, v, avl, pred)
    elif v > n.val:
        n.right = delete(n.right, v, avl, pred)
    else:
        if not n.left or not n.right:
            child = n.left or n.right
            LOG.append(f"{v} is a leaf -> just remove it" if child is None
                       else f"{v} has one child -> replace it by its child {child.val}")
            return child
        if pred:
            r = n.left
            while r.right:
                r = r.right
            LOG.append(f"{v} has two children -> replace by in-order PREDECESSOR {r.val} "
                       f"(largest in left subtree), then delete {r.val} from left subtree")
            n.val = r.val
            n.left = delete(n.left, r.val, avl, pred)
        else:
            r = n.right
            while r.left:
                r = r.left
            LOG.append(f"{v} has two children -> replace by in-order SUCCESSOR {r.val} "
                       f"(smallest in right subtree), then delete {r.val} from right subtree")
            n.val = r.val
            n.right = delete(n.right, r.val, avl, pred)
    return rebalance(n) if avl else (fix(n) or n)


def check(n, avl, lo=None, hi=None):
    if n is None:
        return -1
    assert (lo is None or n.val > lo) and (hi is None or n.val < hi), "BST order broken"
    a = check(n.left, avl, lo, n.val)
    b = check(n.right, avl, n.val, hi)
    assert n.h == 1 + max(a, b)
    if avl:
        assert abs(a - b) <= 1, f"AVL broken at {n.val}"
    return n.h


# ---------------------------------------------------------------- driver
def run(ins, dels, avl, pred, label):
    kind = "AVL TREE" if avl else "BINARY SEARCH TREE (not balanced)"
    conv = "predecessor" if pred else "successor"
    print(BAR)
    print(f"  {label}: {kind}   [two-child delete uses in-order {conv}]")
    print(BAR)
    root = None
    rots = 0
    print("\n(a) INSERTIONS:", " ".join(map(str, ins)))
    for v in ins:
        LOG.clear()
        root = insert(root, v, avl)
        check(root, avl)
        rot_lines = [l for l in LOG if "rotation" in l]
        rots += len(rot_lines)
        print(f"\n-- insert {v}" + ("" if rot_lines else ("   (no rotation)" if avl else "")))
        for l in LOG:
            print("   *", l)
        show(root, avl)
    if dels:
        print("\n(b) DELETIONS:", " ".join(map(str, dels)))
        for v in dels:
            LOG.clear()
            root = delete(root, v, avl, pred)
            check(root, avl)
            rot_lines = [l for l in LOG if "rotation" in l]
            rots += len(rot_lines)
            print(f"\n-- delete {v}" + ("" if rot_lines else ("   (no rotation needed)" if avl else "")))
            for l in LOG:
                print("   *", l)
            show(root, avl)
    print(f"\n  [self-check passed: BST order{' + AVL balance' if avl else ''} after every step;"
          f" total rotations = {rots}]\n")
    return root


def nums(s):
    return [int(x) for x in re.findall(r"-?\d+", s or "")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["bst", "avl", "both"], default=None)
    ap.add_argument("--insert", default=None)
    ap.add_argument("--delete", default=None, help="deletes for both trees")
    ap.add_argument("--bst-delete", default=None)
    ap.add_argument("--avl-delete", default=None)
    ap.add_argument("--pred", action="store_true")
    ap.add_argument("--both-conventions", action="store_true")
    a = ap.parse_args()
    if a.insert is None:
        a.mode = input("mode (bst/avl/both) [both]: ").strip() or "both"
        a.insert = input("insert values: ")
        if a.mode in ("bst", "both"):
            a.bst_delete = input("BST delete values: ")
        if a.mode in ("avl", "both"):
            a.avl_delete = input("AVL delete values: ")
    mode = a.mode or "both"
    ins = nums(a.insert)
    bd = nums(a.bst_delete if a.bst_delete is not None else a.delete)
    ad = nums(a.avl_delete if a.avl_delete is not None else a.delete)
    convs = [False, True] if a.both_conventions else [a.pred]
    for pred in convs:
        if mode in ("bst", "both"):
            run(ins, bd, False, pred, "(A)")
        if mode in ("avl", "both"):
            run(ins, ad, True, pred, "(B)")


if __name__ == "__main__":
    main()
