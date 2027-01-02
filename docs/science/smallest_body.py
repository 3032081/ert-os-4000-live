#!/usr/bin/env python3
"""Independent geometric sphere proxy for ERT resolution.

This is a transparent analytical proxy, not a field detectability claim:
for electrode spacing a, use a sphere radius r=a/2 and V=4*pi*r**3/3.
The program's current main branch was searched for MINB and contains no such
constant; comparison is therefore reported as unavailable rather than guessed.
"""
import math

def sphere_proxy(spacing_m: float = 1.0):
    r = spacing_m / 2.0
    return r, 4.0 * math.pi * r**3 / 3.0

def main():
    a = 1.0
    r, v = sphere_proxy(a)
    print("spacing_m,radius_m,volume_m3")
    for poles in (16, 48, 128):
        line = (poles - 1) * a
        print(f"{a:.3f},{r:.3f},{v:.6f}  poles={poles} line_length_m={line:.1f}")
    print("MINB comparison: unavailable; no MINB symbol exists on main@48e6a3f.")

if __name__ == "__main__":
    main()
