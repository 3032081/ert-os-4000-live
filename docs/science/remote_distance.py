#!/usr/bin/env python3
"""Finite remote-electrode error in a homogeneous half-space.

Coordinates use a=1: A=(0,0), M=(1,0), N=(2,0).
Pole-dipole: B is the remote current electrode and the program's
infinite-B approximation drops 1/BM-1/BN.
Pole-pole: B and N are both remote; the same point-electrode expression
shows the finite-distance correction. Results are model calculations.
"""
import math

def invdist(p, q):
    return 1.0 / math.hypot(p[0]-q[0], p[1]-q[1])

def pd_error(R, orientation):
    A=(0.0,0.0); M=(1.0,0.0); N=(2.0,0.0)
    B=(R,0.0) if orientation=="along" else (0.0,R)
    local=invdist(A,M)-invdist(A,N)
    finite=local-invdist(B,M)+invdist(B,N)
    return abs((finite-local)/local)*100.0

def pp_error(R, orientation):
    A=(0.0,0.0); M=(1.0,0.0)
    B=(R,0.0) if orientation=="along" else (0.0,R)
    # finite remote current contribution relative to the local A-M term
    return abs(invdist(B,M)/invdist(A,M))*100.0

def main():
    print("method,R_over_a,orientation,error_percent")
    for R in (5,10,20,50,100):
        for o in ("along","perpendicular"):
            print(f"pole-dipole,{R},{o},{pd_error(R,o):.6f}")
            print(f"pole-pole,{R},{o},{pp_error(R,o):.6f}")
if __name__ == "__main__":
    main()
