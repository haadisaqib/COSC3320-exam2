#!/usr/bin/env python3
"""
euclid_inv.py - Q5: multiplicative inverse of a w.r.t. m with Euclid's algorithm.
Prints: division steps, back-substitution, answer, verification.

Run:  python3 euclid_inv.py 131072 32765
      python3 euclid_inv.py            (interactive)
"""
import sys


def solve(a, m):
    print("=" * 66)
    print(f"  Multiplicative inverse of {a} w.r.t. {m}  (find x: {a}*x = 1 mod {m})")
    print("=" * 66)
    a0 = a
    if a >= m:
        q, r = divmod(a, m)
        print(f"\nStep 0: reduce a mod m:  {a} = {q}*{m} + {r}   so  {a} = {r} (mod {m})")
        a = r
    # forward Euclid on (m, a)
    print("\n(1) Euclid's algorithm (divide until remainder 1):")
    rows = []          # (dividend, q, divisor, rem)
    x, y = m, a
    while y != 0:
        q, r = divmod(x, y)
        rows.append((x, q, y, r))
        print(f"    {x} = {q}*{y} + {r}")
        x, y = y, r
    g = x
    if g != 1:
        print(f"\n  gcd({a0},{m}) = {g} != 1  ->  NO multiplicative inverse exists.")
        return None
    # extended table
    print("\n(2) Extended table  (each remainder r_i = s_i*m + t_i*a):")
    print(f"    {'r':>12} {'q':>8} {'s':>10} {'t':>10}")
    r0, r1, s0, s1, t0, t1 = m, a, 1, 0, 0, 1
    print(f"    {r0:>12} {'':>8} {s0:>10} {t0:>10}")
    print(f"    {r1:>12} {'':>8} {s1:>10} {t1:>10}")
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        s0, s1 = s1, s0 - q * s1
        t0, t1 = t1, t0 - q * t1
        if r1 != 0:
            print(f"    {r1:>12} {q:>8} {s1:>10} {t1:>10}")
    s, t = s0, t0      # 1 = s*m + t*a
    # back-substitution in textbook form
    print("\n(3) Back-substitution (rewrite each line as remainder = dividend - q*divisor):")
    eq = [r for r in rows if r[3] != 0]
    for (dv, q, ds, r) in eq:
        print(f"    {r} = {dv} - {q}*{ds}")
    # express 1 step by step: 1 = c1*A + c2*B, substitute upward
    dv, q, ds, r = eq[-1]
    c_big, c_small, big, small = 1, -q, dv, ds   # 1 = c_big*big + c_small*small
    print(f"\n    1 = {c_big}*{big} + ({c_small})*{small}")
    for (dv2, q2, ds2, r2) in reversed(eq[:-1]):
        # small == r2 = dv2 - q2*ds2 ; big == ds2
        assert small == r2 and big == ds2
        c_big, c_small, big, small = c_small, c_big - q2 * c_small, dv2, ds2
        print(f"      = {c_big}*{big} + ({c_small})*{small}")
    x = t % m
    print(f"\n    So 1 = ({s})*{m} + ({t})*{a}  ->  coefficient of {a} is {t}")
    if t < 0:
        print(f"    Make it positive: {t} + {m} = {x}")
    print(f"\n  ANSWER: inverse of {a0} w.r.t. {m} is  {x}")
    print(f"  CHECK : {a0} * {x} = {a0 * x} = {a0 * x // m}*{m} + {a0 * x % m}   ->  remainder 1  OK")
    assert a0 * x % m == 1
    return x


def main():
    if len(sys.argv) >= 3:
        a, m = int(sys.argv[1]), int(sys.argv[2])
    else:
        a = int(input("a (number to invert) = ").replace(" ", ""))
        m = int(input("m (modulus, 'w.r.t.') = ").replace(" ", ""))
    solve(a, m)


if __name__ == "__main__":
    main()
