"""Derived arithmetic kernel; scales from original QuantumLadder.
Constant tables and original dynamic precision policy remain separate.
"""
BASES = (70, 566, 3754)

def integer(n):
    if type(n) is not int:
        raise TypeError("integer required")
    return n

def base(s):
    integer(s)
    if s not in BASES:
        raise ValueError("unsupported scale")
    return s

def round_ratio(n, d):
    """Nearest integer, ties away from zero."""
    integer(n)
    integer(d)
    if d == 0:
        raise ZeroDivisionError
    sign = -1 if (n < 0) != (d < 0) else 1
    q, r = divmod(abs(n), abs(d))
    return sign * (q + (2*r >= abs(d)))

class QuantumLadder:
    @staticmethod
    def convert(val, src_base, dst_base):
        return round_ratio(integer(val)*base(dst_base), base(src_base))

class OZCalculativeEngine:
    def __init__(self, default_base=70):
        self.base = base(default_base)

    def mul_fixed(self, a_val, b_val, base=None):
        s = self.base if base is None else globals()["base"](base)
        return round_ratio(integer(a_val)*integer(b_val), s)

    def div_fixed(self, a_val, b_val, base=None):
        s = self.base if base is None else globals()["base"](base)
        return round_ratio(integer(a_val)*s, integer(b_val))

    def from_ratio(self, numerator, denominator, scale=None):
        s = self.base if scale is None else base(scale)
        return round_ratio(integer(numerator)*s, integer(denominator))

if __name__ == "__main__":
    for s in BASES:
        e = OZCalculativeEngine(s)
        assert e.mul_fixed(-s, s) == -s
        assert e.div_fixed(s, -s) == -s
        assert e.div_fixed(-s, -s) == s
        assert e.from_ratio(1, 2) == s//2
        for t in BASES:
            for n in range(-100, 101):
                v = QuantumLadder.convert(n,s,t)
                assert v == -QuantumLadder.convert(-n,s,t)
                assert 2*abs(v*s-n*t) <= s
    assert round_ratio(-1,2)==-1
    assert round_ratio(1,2)==1
    try:
        round_ratio(1,0)
    except ZeroDivisionError:
        pass
    else:
        raise AssertionError("division by zero")
    print("ladder self-test PASS")
