"""Run a Python calculator on numbers that remember how they were worked out.

A calculator is ordinary Python. Run on :class:`Sym` numbers it does its real
work, and each result carries the arithmetic that produced it as a tree of
nodes. Every comparison the calculator branches on is recorded with the side
taken, so many runs together give the calculator's branches and, per branch,
its results as expressions in the harness's formula language.

Nothing here knows any one calculator: it models Python's numbers (float,
int, Decimal, the math module, min, max, round) and nothing else.
"""

from __future__ import annotations

import builtins
import decimal
import math
import sys
from contextlib import contextmanager
from fractions import Fraction
from typing import Any

# ---- nodes: ("in", name) ("c", number) ("op", sign, a, b) ("neg", a) ("fn", name, args...)
# ----        ("if", cond, a, b) ("cmp", sign, a, b) ("and", a, b) ("or", a, b)

HARNESS_FUNCS = ("min", "max", "abs", "round", "sqrt", "log", "exp")
_FLIP = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!=", "!=": "=="}


class Unsupported(Exception):
    """The calculator used something a harness formula has no word for."""


class NoFigure(Exception):
    """This run reached a figure a formula cannot hold; the run counts as a refusal on its branch."""


def const(value: float) -> tuple:
    value = float(value)
    if not math.isfinite(value):
        raise NoFigure("the calculator works with an infinite figure here, which a formula cannot hold")
    return ("c", int(value) if value.is_integer() and abs(value) < 1e15 else value)


def node_of(x: Any) -> tuple:
    if isinstance(x, Sym):
        return x.node
    if isinstance(x, (bool, int, float, decimal.Decimal, Fraction)):
        return const(float(x))
    raise TypeError(f"not a number: {type(x).__name__}")


def negate(cond: tuple) -> tuple:
    if cond[0] == "cmp":
        return ("cmp", _FLIP[cond[1]], cond[2], cond[3])
    if cond[0] == "and":
        return ("or", negate(cond[1]), negate(cond[2]))
    if cond[0] == "or":
        return ("and", negate(cond[1]), negate(cond[2]))
    raise ValueError(f"not a condition: {cond[0]}")


def emit(node: tuple, calls: dict[tuple, str] | None = None, top: bool = True) -> str:
    """The node as harness formula text. `calls` maps a node to the formula call that gives it."""
    if calls and not top and node in calls:
        return calls[node]
    kind = node[0]
    e = lambda n: emit(n, calls, False)  # noqa: E731
    if kind == "in":
        return node[1]
    if kind == "c":
        text = repr(node[1])
        return f"({text})" if text.startswith("-") else text
    if kind == "op":
        return f"({e(node[2])} {node[1]} {e(node[3])})"
    if kind == "neg":
        return f"(-{e(node[1])})"
    if kind == "fn":
        return f"{node[1]}({', '.join(e(a) for a in node[2:])})"
    if kind == "if":
        return f"({e(node[2])} if {e(node[1])} else {e(node[3])})"
    if kind == "cmp":
        return f"({e(node[2])} {node[1]} {e(node[3])})"
    if kind in ("and", "or"):
        return f"({e(node[1])} {kind} {e(node[2])})"
    raise ValueError(kind)


def inputs_of(node: tuple, seen: set | None = None) -> list[str]:
    """Input names a node reads, in first-use order."""
    out: list[str] = []
    stack, done = [node], set()
    while stack:
        n = stack.pop()
        if id(n) in done:
            continue
        done.add(id(n))
        if n[0] == "in":
            if n[1] not in out:
                out.append(n[1])
        else:
            stack.extend(a for a in reversed(n[1:]) if isinstance(a, tuple))
    return out


def subnodes(node: tuple) -> set[tuple]:
    out, stack = set(), [node]
    while stack:
        n = stack.pop()
        if n in out:
            continue
        out.add(n)
        stack.extend(a for a in n[1:] if isinstance(a, tuple))
    return out


class Trace:
    def __init__(self) -> None:
        self.path: list[tuple[tuple, bool]] = []
        self.lookups = 0  # times a traced number was used as a key: a table read no comparison records


_TRACE: Trace | None = None
_ARITH = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
    "//": lambda a, b: a // b,
    "%": lambda a, b: a % b,
    "**": lambda a, b: a**b,
}
_COMPARE = {
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
}
_NUMBERS = (bool, int, float, decimal.Decimal, Fraction)


class SymBool:
    """A comparison on a traced number. Asking it for its truth records the branch."""

    def __init__(self, value: bool, node: tuple) -> None:
        self.value, self.node = bool(value), node

    def __bool__(self) -> bool:
        if _TRACE is not None:
            _TRACE.path.append((self.node, self.value))
        return self.value

    def __and__(self, other: Any) -> Any:
        if isinstance(other, SymBool):
            return SymBool(self.value and other.value, ("and", self.node, other.node))
        return other if self else self

    def __or__(self, other: Any) -> Any:
        if isinstance(other, SymBool):
            return SymBool(self.value or other.value, ("or", self.node, other.node))
        return self if self else other

    def __invert__(self) -> SymBool:
        return SymBool(not self.value, negate(self.node))


def _guard(cond: tuple, holds: bool) -> None:
    """Record a condition the next step needs: where it fails the calculator stops, and that is a branch."""
    if _TRACE is not None:
        _TRACE.path.append((cond, holds))


def _binary(sign: str, reflected: bool = False):
    def method(self: Sym, other: Any) -> Any:
        if not isinstance(other, _NUMBERS):
            return NotImplemented
        a, b = (other, self) if reflected else (self, other)
        if sign in ("/", "//", "%") and isinstance(b, Sym):
            _guard(("cmp", "!=", b.node, const(0)), float(b) != 0)  # a division by zero is a branch too
        value = _ARITH[sign](float(a), float(b))
        if isinstance(value, complex):
            raise ValueError("a negative number to a fractional power")
        return Sym(value, ("op", sign, node_of(a), node_of(b)))

    return method


def _comparison(sign: str):
    def method(self: Sym, other: Any) -> Any:
        if other is None or not isinstance(other, _NUMBERS):
            return {"==": False, "!=": True}.get(sign, NotImplemented)
        if not isinstance(other, Sym) and not math.isfinite(float(other)):
            return _COMPARE[sign](float(self), float(other))  # against an unbounded limit: the same for every input
        return SymBool(_COMPARE[sign](float(self), float(other)), ("cmp", sign, self.node, node_of(other)))

    return method


def _floor(x: Any) -> tuple:
    return ("op", "//", node_of(x), const(1))


def _ceil(x: Any) -> tuple:
    return ("neg", ("op", "//", ("neg", node_of(x)), const(1)))


class Sym(float):
    """A float that carries the expression it was worked out by."""

    node: tuple

    def __new__(cls, value: float, node: tuple) -> Sym:
        self = super().__new__(cls, value)
        self.node = node
        return self

    __add__, __radd__ = _binary("+"), _binary("+", True)
    __sub__, __rsub__ = _binary("-"), _binary("-", True)
    __mul__, __rmul__ = _binary("*"), _binary("*", True)
    __truediv__, __rtruediv__ = _binary("/"), _binary("/", True)
    __floordiv__, __rfloordiv__ = _binary("//"), _binary("//", True)
    __mod__, __rmod__ = _binary("%"), _binary("%", True)
    __pow__, __rpow__ = _binary("**"), _binary("**", True)
    __lt__, __le__, __gt__, __ge__ = _comparison("<"), _comparison("<="), _comparison(">"), _comparison(">=")
    __eq__, __ne__ = _comparison("=="), _comparison("!=")

    def __hash__(self) -> int:
        if _TRACE is not None:
            _TRACE.lookups += 1
        return float.__hash__(self)

    def __bool__(self) -> bool:
        value = float(self) != 0
        if _TRACE is not None:
            _TRACE.path.append((("cmp", "!=", self.node, const(0)), value))
        return value

    def __neg__(self) -> Sym:
        return Sym(-float(self), ("neg", self.node))

    def __pos__(self) -> Sym:
        return self

    def __abs__(self) -> Sym:
        return Sym(abs(float(self)), ("fn", "abs", self.node))

    def __round__(self, digits: Any = None) -> Sym:
        if isinstance(digits, Sym):
            raise Unsupported("rounds to a number of places worked out from an input")
        if digits is None:
            return Sym(float(round(float(self))), ("fn", "round", self.node))
        return Sym(round(float(self), int(digits)), ("fn", "round", self.node, const(int(digits))))

    def __floor__(self) -> Sym:
        return Sym(float(math_floor(float(self))), _floor(self))

    def __ceil__(self) -> Sym:
        return Sym(float(math_ceil(float(self))), _ceil(self))

    def __trunc__(self) -> Sym:
        value = float(self)
        node = ("if", ("cmp", ">=", self.node, const(0)), _floor(self), _ceil(self))
        return Sym(float(int(value)), node)

    # ---- what code written for Decimal asks of a number ----
    def normalize(self, context: Any = None) -> Sym:
        return self

    def is_finite(self) -> bool:
        return math.isfinite(float(self))

    def is_nan(self) -> bool:
        return False

    def is_zero(self) -> Any:
        return self == 0

    def is_signed(self) -> Any:
        return self < 0

    def copy_abs(self) -> Sym:
        return abs(self)

    def sqrt(self, context: Any = None) -> Sym:
        return sym_sqrt(self)

    def _rounded(self, places: int, rounding: str | None) -> Sym:
        scale = 10.0**places
        scaled = self * scale if places else self
        if rounding in (None, decimal.ROUND_HALF_EVEN):
            return round(self, places)
        if rounding == decimal.ROUND_HALF_UP:
            away = ("if", ("cmp", ">=", scaled.node, const(0)), _floor(scaled + 0.5), _ceil(scaled - 0.5))
            value = float(decimal.Decimal(repr(float(scaled))).to_integral_value(decimal.ROUND_HALF_UP))
            whole = Sym(value, away)
        elif rounding == decimal.ROUND_CEILING:
            whole = scaled.__ceil__()
        elif rounding == decimal.ROUND_FLOOR:
            whole = scaled.__floor__()
        elif rounding == decimal.ROUND_DOWN:
            whole = scaled.__trunc__()
        else:
            raise Unsupported(f"rounding mode {rounding}")
        return whole / scale if places else whole

    def quantize(self, exp: Any, rounding: str | None = None, context: Any = None) -> Sym:
        places = -decimal.Decimal(exp).as_tuple().exponent
        return self._rounded(int(places), rounding or decimal.getcontext().rounding)

    def to_integral_value(self, rounding: str | None = None, context: Any = None) -> Sym:
        return self._rounded(0, rounding or decimal.getcontext().rounding)

    to_integral = to_integral_exact = to_integral_value


math_floor, math_ceil = math.floor, math.ceil


class SymStr(str):
    """The text of a traced number: reading it back as a number gives the traced number."""

    sym: Sym


def _one(name: str, fn):
    def wrapped(x: Any, *rest: Any) -> Any:
        if not isinstance(x, Sym) and not any(isinstance(r, Sym) for r in rest):
            return fn(x, *rest)
        if rest:
            raise Unsupported(f"{name} with {len(rest) + 1} arguments")
        if name == "sqrt":
            _guard(("cmp", ">=", node_of(x), const(0)), float(x) >= 0)
        return Sym(fn(float(x)), ("fn", name, node_of(x)))

    return wrapped


sym_sqrt = _one("sqrt", math.sqrt)
sym_exp = _one("exp", math.exp)
_LOG = math.log


def sym_log(x: Any, base: Any = None) -> Any:
    if not isinstance(x, Sym) and not isinstance(base, Sym):
        return _LOG(x) if base is None else _LOG(x, base)
    if isinstance(x, Sym):
        _guard(("cmp", ">", x.node, const(0)), float(x) > 0)
    top = Sym(_LOG(float(x)), ("fn", "log", node_of(x)))
    return top if base is None else top / (sym_log(base) if isinstance(base, Sym) else _LOG(base))


def _no_word(name: str, fn):
    def wrapped(*args: Any) -> Any:
        if any(isinstance(a, Sym) for a in args):
            raise Unsupported(f"{name}(): a harness formula has no such function")
        return fn(*args)

    return wrapped


_MATH = {
    "sqrt": sym_sqrt,
    "exp": sym_exp,
    "log": sym_log,
    "log10": lambda x: sym_log(x, 10.0),
    "log2": lambda x: sym_log(x, 2.0),
    "pow": lambda a, b: (a**b if isinstance(a, Sym) or isinstance(b, Sym) else _POW(a, b)),
    "fabs": lambda x: abs(x) if isinstance(x, Sym) else _FABS(x),
    "hypot": lambda a, b: sym_sqrt(a * a + b * b) if isinstance(a, Sym) or isinstance(b, Sym) else _HYPOT(a, b),
    "radians": lambda x: x * (math.pi / 180.0) if isinstance(x, Sym) else _RADIANS(x),
    "degrees": lambda x: x * (180.0 / math.pi) if isinstance(x, Sym) else _DEGREES(x),
}
_POW, _FABS, _HYPOT, _RADIANS, _DEGREES = math.pow, math.fabs, math.hypot, math.radians, math.degrees
for _name in ("sin", "cos", "tan", "asin", "acos", "atan", "atan2", "sinh", "cosh", "tanh", "erf", "gamma", "copysign"):
    _MATH[_name] = _no_word(_name, getattr(math, _name))


def _extreme(name: str):
    real = getattr(builtins, name)

    def wrapped(*args: Any, **kw: Any) -> Any:
        if kw or not args:
            return real(*args, **kw)
        items = list(args[0]) if len(args) == 1 and not isinstance(args[0], _NUMBERS) else list(args)
        if len(args) == 1 and isinstance(args[0], _NUMBERS):
            return real(*args)
        if not any(isinstance(i, Sym) for i in items) or not all(isinstance(i, _NUMBERS) for i in items):
            return real(items)
        if len(items) == 1:
            return items[0]
        return Sym(real(float(i) for i in items), ("fn", name, *(node_of(i) for i in items)))

    return wrapped


class _Stands(type):
    """A stand-in for a builtin type: the same answers to isinstance, its own answer to a call."""

    real: type

    def __instancecheck__(cls, obj: Any) -> bool:
        return isinstance(obj, cls.real) or (cls.real is decimal.Decimal and isinstance(obj, Sym))

    def __subclasscheck__(cls, sub: type) -> bool:
        return issubclass(sub, cls.real)

    def __getattr__(cls, name: str) -> Any:
        return getattr(cls.real, name)

    def __call__(cls, *args: Any, **kw: Any) -> Any:
        if len(args) == 1 and not kw:
            x = args[0]
            if isinstance(x, SymStr):
                x = x.sym
            if isinstance(x, Sym):
                if cls.real is int:
                    return x.__trunc__()
                if cls.real is str:
                    text = SymStr(cls._text(float(x)))
                    text.sym = x
                    return text
                return x
        return cls.real(*args, **kw)


def _stand_in(real: type, text=None) -> type:
    return _Stands(real.__name__, (), {"real": real, "_text": staticmethod(text or str)})


_STAND = {
    "float": _stand_in(float),
    "int": _stand_in(int),
    "str": _stand_in(str, str),
    "Decimal": _stand_in(decimal.Decimal),
}


def _sym_repr(x: Any) -> Any:
    if isinstance(x, Sym):
        text = SymStr(float.__repr__(x))
        text.sym = x
        return text
    return builtins.repr(x)


@contextmanager
def traced(prefix: str):
    """Within it, every loaded module whose name starts with `prefix` computes on Sym numbers faithfully."""
    global _TRACE
    names = {"float": _STAND["float"], "int": _STAND["int"], "str": _STAND["str"], "repr": _sym_repr}
    names.update({"min": _extreme("min"), "max": _extreme("max")})
    undo: list[tuple[dict, str, Any]] = []
    missing = object()
    math_real = {name: getattr(math, name) for name in _MATH}
    by_real = {id(fn): _MATH[name] for name, fn in math_real.items()}
    for mod_name, mod in list(sys.modules.items()):
        if mod is None or not (mod_name == prefix or mod_name.startswith(prefix + ".")):
            continue
        space = mod.__dict__
        for key, value in list(space.items()):
            if value is decimal.Decimal:
                undo.append((space, key, value))
                space[key] = _STAND["Decimal"]
            elif id(value) in by_real and callable(value):
                undo.append((space, key, value))
                space[key] = by_real[id(value)]
        for key, stand in names.items():
            if key not in space:
                undo.append((space, key, missing))
                space[key] = stand
    for name, fn in _MATH.items():
        setattr(math, name, fn)
    _TRACE = Trace()
    try:
        yield _TRACE
    finally:
        _TRACE = None
        for name, fn in math_real.items():
            setattr(math, name, fn)
        for space, key, value in reversed(undo):
            if value is missing:
                space.pop(key, None)
            else:
                space[key] = value


# ---- many runs together: the calculator's branches ----


class Inconsistent(Exception):
    """Two runs that took the same branches met different comparisons: the calculator is not a pure function."""


def add_run(tree: dict, path: list[tuple[tuple, bool]], leaf: dict) -> None:
    here = tree
    for cond, taken in path:
        if "cond" not in here:
            if here:
                raise Inconsistent("a run goes on where another one ended")
            here["cond"] = cond
        elif here["cond"] != cond:
            raise Inconsistent("the same branches lead to different comparisons")
        here = here.setdefault(taken, {})
    if "cond" in here:
        raise Inconsistent("a run ends where another one goes on")
    here.setdefault("leaf", leaf)
    here["runs"] = here.get("runs", 0) + 1


def assemble(tree: dict, pick) -> tuple | None:
    """One expression over all branches for the value `pick(leaf)` gives (None: no figure on that branch).

    A branch with no figure (a refusal, or one no run reached) gives way to its sibling: a formula cannot refuse.
    """
    if "cond" not in tree:
        return pick(tree["leaf"]) if "leaf" in tree else None
    yes = assemble(tree[True], pick) if True in tree else None
    no = assemble(tree[False], pick) if False in tree else None
    if yes is None or no is None or yes == no:
        return no if yes is None else yes
    return ("if", tree["cond"], yes, no)


def branches(tree: dict, pick, so_far: tuple = ()) -> list[tuple[tuple, Any]]:
    """Every branch where `pick(leaf)` gives something, with the conditions that lead to it."""
    if "cond" not in tree:
        got = pick(tree["leaf"]) if "leaf" in tree else None
        return [] if got is None else [(so_far, got)]
    out = []
    for taken in (True, False):
        if taken in tree:
            cond = tree["cond"] if taken else negate(tree["cond"])
            out += branches(tree[taken], pick, (*so_far, cond))
    return out


def unreached(tree: dict) -> int:
    """Sides of a comparison that no run took."""
    if "cond" not in tree:
        return 0
    return sum(unreached(tree[t]) if t in tree else 1 for t in (True, False))
