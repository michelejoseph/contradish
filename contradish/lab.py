"""
contradish.lab -- everything in contradish beyond the change certificate.

The research instruments, CAI-Bench runners, the Guard and Gateway, the memory compiler,
transition contracts, the experimental cluster, and so on. `from contradish.lab import X` works for
every name that `from contradish import X` ever did (and that still works too); `contradish` itself
documents only the change certificate: certify_change, verify, CHANGE_KINDS.
"""
import contradish as _c

__all__ = list(_c._LAB_ALL)
globals().update({name: getattr(_c, name) for name in __all__})


def __getattr__(name):
    # the experimental cluster stays lazy, with its warning, exactly as on `contradish`
    if name in _c._EXPERIMENTAL_SYMBOLS:
        return getattr(_c, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__():
    return sorted(set(__all__) | set(_c._EXPERIMENTAL_SYMBOLS))
