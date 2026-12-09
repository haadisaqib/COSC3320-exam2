#!/usr/bin/env python3
"""
sorted_check.py - Q8: least number of comparisons to conclude that a given
array of n elements is sorted.  Answer: n - 1.  Prints proof + brute-force check.

Run:  python3 sorted_check.py [n]
"""
import itertools
import sys


def main():
    n = sys.argv[1] if len(sys.argv) > 1 else "n"
    m = f"{int(n) - 1}" if n != "n" else "n-1"
    print("=" * 66)
    print(f"  Q8: least # comparisons to conclude an array of {n} elements is sorted")
    print("=" * 66)
    print(f"""
ANSWER:  {m} comparisons  (n - 1).

UPPER BOUND (algorithm):
  for i := 1 to n-1 do
     if A[i] > A[i+1] then return "not sorted";
  return "sorted";
  If all n-1 adjacent pairs satisfy A[i] <= A[i+1], then by transitivity
  A[1] <= A[2] <= ... <= A[n]: the array is sorted. Uses exactly n-1 comparisons.

LOWER BOUND (adversary argument): fewer than n-1 comparisons cannot suffice.
  Suppose an algorithm declares a sorted array A[1] < A[2] < ... < A[n] sorted
  without ever comparing some adjacent pair A[i], A[i+1].
  Swap these two values. Every comparison the algorithm made involving
  A[i] or A[i+1] and some other A[k] gives the same answer, because no other
  value lies between A[i] and A[i+1]. So the algorithm behaves identically and
  again answers "sorted" - but the new array is NOT sorted. Contradiction.
  Hence every one of the n-1 adjacent pairs must be compared: >= n-1 comparisons.
  (Equivalently: with < n-1 comparisons the comparison graph is disconnected,
  so the relative order of two components is unknown.)

Therefore the least number is exactly n - 1  (= {m}).
""")
    # brute force: a set S of compared pairs certifies sortedness iff S contains all adjacent pairs
    for k in range(2, 6):
        pairs = list(itertools.combinations(range(k), 2))
        best = None
        for size in range(0, len(pairs) + 1):
            for S in itertools.combinations(pairs, size):
                ok = True
                for perm in itertools.permutations(range(k)):
                    if list(perm) == sorted(perm):
                        continue
                    # perm consistent with all comparisons of identity (i<j -> a[i]<a[j])?
                    if all(perm[i] < perm[j] for i, j in S):
                        ok = False
                        break
                if ok:
                    best = size
                    break
            if best is not None:
                break
        assert best == k - 1
    print("  [brute-force check: for n = 2..5 the minimum is n-1 - OK]")


if __name__ == "__main__":
    main()
