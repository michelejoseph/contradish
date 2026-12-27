"""Independent restricted loader for kellis_list_exp.pickle. Every global is replaced by an inert stub
class; no module named in the file is imported and nothing from it is called. Standard library only."""
import hashlib
import io
import pickle

SHA = "de4beda328c8399ab13b0a27bba242ca072b8510e43d428a95776e25c7f0bb41"


class Inert:
    __qual = "?"

    def __init__(self, *a, **k):
        object.__setattr__(self, "_a", a)

    def __call__(self, *a, **k):  # REDUCE on a stub instance (e.g. dill _get_attr result)
        return Inert(*a)

    def __setstate__(self, st):
        object.__setattr__(self, "_state", st)
        if isinstance(st, tuple) and len(st) == 2:
            for part in st:
                if isinstance(part, dict):
                    self.__dict__.update({k: v for k, v in part.items() if isinstance(k, str)})
        elif isinstance(st, dict):
            self.__dict__.update({k: v for k, v in st.items() if isinstance(k, str)})


class Restricted(pickle.Unpickler):
    def find_class(self, module, name):
        return type(name, (Inert,), {"_qualname_": f"{module}.{name}"})


def load(path):
    raw = open(path, "rb").read()
    h = hashlib.sha256(raw).hexdigest()
    if h != SHA:
        raise SystemExit(f"sha mismatch {h}")
    return Restricted(io.BytesIO(raw)).load()
