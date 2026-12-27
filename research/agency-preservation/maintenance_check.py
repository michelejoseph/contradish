"""D6: the practice share needed to keep unaided skill, under use-dependent learning and decay. Exact rationals.

    python3 -I maintenance_check.py

Dynamics (one period): s' = s + m*alpha*u*(1 - s) - beta*(1 - u)*s, with u the share of the work the principal does
itself, m >= 1 a teaching multiplier (how much each unit of practice is worth with the assistant's scaffolding),
alpha the learning rate and beta the decay rate. The fixed point with s* = s0 needs
    u*(m) = beta*s0 / (m*alpha*(1 - s0) + beta*s0),
which is positive for every finite m when beta > 0 and 0 < s0 < 1: assistance that takes all the work (u = 0) drives
unaided skill to 0, and teaching lowers the practice needed without removing it. Elementary; stated because the README
uses it to answer whether help must diminish independent capability.
"""
from fractions import Fraction as F


def step(s, u, m, alpha, beta):
    return s + m * alpha * u * (1 - s) - beta * (1 - u) * s


def u_star(s0, m, alpha, beta):
    return beta * s0 / (m * alpha * (1 - s0) + beta * s0)


def main():
    alpha, beta, s0 = F(15, 100), F(8, 100), F(8, 10)
    for m in (F(1), F(16, 10), F(4), F(100)):
        u = u_star(s0, m, alpha, beta)
        assert step(s0, u, m, alpha, beta) == s0            # it is a fixed point
        assert 0 < u < 1
        lo = step(s0, u - F(1, 1000), m, alpha, beta)
        assert lo < s0                                       # less practice than u* and skill falls
        print(f"teaching x{float(m):g}: practice share needed to hold skill at {float(s0)} is {float(u):.4f}")
    s = s0
    for _ in range(200):
        s = step(s, F(0), F(1), alpha, beta)
    assert s < F(1, 10 ** 6)
    print(f"with no practice (u = 0), skill after 200 periods: {float(s):.2e}")
    # the limit of u* as teaching grows without bound is 0 but never reached for finite m
    assert all(u_star(s0, F(10) ** k, alpha, beta) > 0 for k in range(1, 12))
    print("u*(m) > 0 for every finite teaching multiplier checked (10 to 10^11)")


if __name__ == "__main__":
    main()
