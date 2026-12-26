"""
contradish.research: the research lab behind contradish.

The instruments, studies, benchmarks and demonstrations that the standing core (contradish.core and the modules
beside it in contradish/) grew out of. Every module here is also importable under its old name, contradish.<name>,
and runs as python -m contradish.<name>; the two names are one module object. The names exported from contradish
for these modules are collected in contradish.lab.

Preregistered instruments whose sha256 is pinned in a preregistration stay at contradish/<name>.py, byte for byte,
and so do the independent checkers (*_check.py) and the files they load.
"""


def __getattr__(name):
    # A research module reaches the package's attributes as it always did (`from . import __version__`).
    if name == "__version__":
        import contradish
        return contradish.__version__
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
