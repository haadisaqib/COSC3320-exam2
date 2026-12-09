#!/usr/bin/env python3
"""
bst_print.py - Q3: print the n values of a (general, not necessarily AVL)
search tree in ascending or descending order + worst-case time/space.

Run:  python3 bst_print.py desc
      python3 bst_print.py asc 5 6 7 8 9 1 2 3 4 0     (also shows the order on a real tree)
"""
import sys
import bst_avl as T


def main():
    a = sys.argv[1:] or input("asc or desc (optionally followed by values): ").split()
    desc = a[0].lower().startswith("d")
    first, second = ("right", "left") if desc else ("left", "right")
    word = "DESCENDING" if desc else "ASCENDING"
    fn = "printDesc" if desc else "printAsc"
    print("=" * 66)
    print(f"  Q3: print search tree values in {word} order")
    print("=" * 66)
    print(f"""
ALGORITHM (in-order traversal, {first} subtree first):

  procedure {fn}(N: node)
  begin
     if N = nil then return;          // empty subtree
     {fn}(N.{first});            // all values {'larger' if desc else 'smaller'} than N.value
     print(N.value);
     {fn}(N.{second});           // all values {'smaller' if desc else 'larger'} than N.value
  end
  Call: {fn}(root)

CORRECTNESS: by the search-tree property every value in N.{first} is
{'>' if desc else '<'} N.value {'>' if desc else '<'} every value in N.{second}; by induction on the
subtree size each call prints its subtree in {word.lower()} order.

WORST-CASE TIME: O(n)  (in fact Theta(n))
  Each of the n nodes is visited exactly once with O(1) work, plus O(1)
  per nil pointer (n+1 of them):  T(n) = T(k) + T(n-k-1) + c  ->  T(n) = O(n).
  It cannot be less: all n values must be printed.

WORST-CASE SPACE: O(n)
  Extra space = recursion stack = O(height + 1). The tree is not necessarily
  balanced: worst case is a degenerate (linear) tree, e.g. values inserted in
  sorted order, height n-1 -> n stack frames -> O(n).
  (For a balanced/AVL tree it would be O(log n).)
""")
    vals = [int(x) for x in a[1:]]
    if vals:
        root = None
        for v in vals:
            root = T.insert(root, v, False)
        print("Example tree (plain BST insert):")
        T.show(root, False)
        out = []

        def rec(n):
            if n:
                rec(n.right if desc else n.left)
                out.append(n.val)
                rec(n.left if desc else n.right)
        rec(root)
        print("Printed:", " ".join(map(str, out)), f"   (height {root.h})")


if __name__ == "__main__":
    main()
