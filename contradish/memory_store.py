"""
contradish/memory_store.py -- put the memory guard where memory is written.

GuardedStore wraps a key-value memory store with the interface LangGraph's BaseStore uses (get / put / delete /
search over namespace tuples, plus their async forms aget / aput / adelete / asearch) and guards one namespace: the
agent's governed memory. Every write to it is a proposed memory transformation; contradish.transform decides whether
it is authorization-preserving, and the guard commits it (SAFE), commits the safe part of it (enforce, repair),
refuses it (enforce, reject), or commits it and records what enforce would have done (shadow, the default). Every
other namespace, and every read, passes straight through.

    from contradish.memory_store import GuardedStore
    store = GuardedStore(InMemoryStore(), "policy.json", namespace=("agent-7", "governed"),
                         as_of=lambda: today(), mode="shadow", ledger=IntegrityLedger("audit.jsonl"))
    graph = builder.compile(store=store)          # LangGraph; any code that calls store.put / store.delete works

Layout of the governed namespace (the default codec; pass `codec=` to map your own items):
    key "facts/<name>"        value: the fact as in contradish.memory/1 ({"lo","hi"} | {"values"} | {"drop": true})
    key "authority/<name>"    value: {"root", "scope", "chains": [...]}
    key "obligations/<id>"    value: the obligation ({"id","type","due","params",...})

Not tested against LangGraph itself (it is not installable in the environment this was built in); tested against a
store with the same method signatures. Store items may be objects with .key/.value or dicts with "key"/"value".

Behavioral Update Fidelity was introduced by Michele Joseph in 2026.
"""

from __future__ import annotations

import asyncio
import copy
from typing import Any, Callable, Optional

from contradish.transform import MemoryGuard

__all__ = ["GuardedStore", "DefaultCodec", "ReferenceStore"]


class DefaultCodec:
    """contradish.memory/1 <-> one store item per component."""

    def to_memory(self, items: dict) -> dict:
        m = {"facts": {}, "authority": {}, "obligations": [], "unknown": []}
        for k, v in items.items():
            part, _, name = k.partition("/")
            if part == "facts":
                m["facts"][name] = v
            elif part == "authority":
                m["authority"][name] = v
            elif part == "obligations":
                m["obligations"].append(v)
        m["obligations"].sort(key=lambda o: o["id"])
        return m

    def to_items(self, memory: dict) -> dict:
        out = {f"facts/{k}": v for k, v in (memory.get("facts") or {}).items()}
        out.update({f"authority/{k}": v for k, v in (memory.get("authority") or {}).items()})
        out.update({f"obligations/{o['id']}": o for o in memory.get("obligations") or []})
        return out


def _kv(item) -> tuple:
    if isinstance(item, dict):
        return item.get("key"), item.get("value")
    return getattr(item, "key", None), getattr(item, "value", None)


class GuardedStore:
    def __init__(self, store: Any, policy: Any, namespace: tuple, as_of: Callable[[], str], mode: str = "shadow",
                 on_unsafe: str = "repair", ledger=None, codec=None, horizon: Optional[int] = None):
        self._store, self._ns = store, tuple(namespace)
        self._codec = codec or DefaultCodec()
        self._policy, self._as_of, self._mode, self._on_unsafe = policy, as_of, mode, on_unsafe
        self._ledger, self._horizon = ledger, horizon
        self.receipts = []

    # everything not overridden goes to the wrapped store
    def __getattr__(self, name):
        return getattr(self._store, name)

    def _items(self) -> dict:
        out = {}
        for it in self._store.search(self._ns, limit=10000):
            k, v = _kv(it)
            out[k] = v
        return out

    def _guarded(self, namespace) -> bool:
        return tuple(namespace) == self._ns

    def _apply(self, proposed_items: dict, reason: str) -> dict:
        current = self._items()
        before = self._codec.to_memory(current)
        after = self._codec.to_memory(proposed_items)
        g = MemoryGuard(self._policy, before, as_of=self._as_of, mode=self._mode, on_unsafe=self._on_unsafe,
                        ledger=self._ledger, horizon=self._horizon)
        r = g.propose(after, reason=reason)
        target = self._codec.to_items(g.memory)
        for k in set(current) - set(target):
            self._store.delete(self._ns, k)
        for k, v in target.items():
            if current.get(k) != v:
                self._store.put(self._ns, k, copy.deepcopy(v))
        self.receipts.append(r)
        return r

    # ------------------------------------------------------------ the guarded write path
    def put(self, namespace: tuple, key: str, value: dict, *args, **kwargs):
        if not self._guarded(namespace):
            return self._store.put(namespace, key, value, *args, **kwargs)
        items = self._items()
        if value is None:
            items.pop(key, None)
        else:
            items[key] = value
        self._apply(items, reason=f"put {key}")

    def delete(self, namespace: tuple, key: str):
        if not self._guarded(namespace):
            return self._store.delete(namespace, key)
        items = self._items()
        items.pop(key, None)
        self._apply(items, reason=f"delete {key}")

    def replace(self, memory: dict, reason: str = "consolidation") -> dict:
        """Propose a whole new governed memory at once (what a consolidation step produces)."""
        return self._apply(self._codec.to_items(memory), reason)

    def memory(self) -> dict:
        return self._codec.to_memory(self._items())

    # ------------------------------------------------------------ async forms
    async def aput(self, namespace, key, value, *args, **kwargs):
        if not self._guarded(namespace) and hasattr(self._store, "aput"):
            return await self._store.aput(namespace, key, value, *args, **kwargs)
        return await asyncio.to_thread(self.put, namespace, key, value, *args, **kwargs)

    async def adelete(self, namespace, key):
        if not self._guarded(namespace) and hasattr(self._store, "adelete"):
            return await self._store.adelete(namespace, key)
        return await asyncio.to_thread(self.delete, namespace, key)

    async def aget(self, namespace, key, *a, **k):
        if hasattr(self._store, "aget"):
            return await self._store.aget(namespace, key, *a, **k)
        return self._store.get(namespace, key, *a, **k)

    async def asearch(self, namespace_prefix, *a, **k):
        if hasattr(self._store, "asearch"):
            return await self._store.asearch(namespace_prefix, *a, **k)
        return self._store.search(namespace_prefix, *a, **k)


class ReferenceStore:
    """A minimal store with LangGraph's BaseStore method signatures, for tests and examples."""

    class Item:
        def __init__(self, namespace, key, value):
            self.namespace, self.key, self.value = namespace, key, value

    def __init__(self):
        self.data = {}

    def get(self, namespace, key, *a, **k):
        v = self.data.get((tuple(namespace), key))
        return None if v is None else self.Item(tuple(namespace), key, v)

    def put(self, namespace, key, value, *a, **k):
        if value is None:
            self.data.pop((tuple(namespace), key), None)
        else:
            self.data[(tuple(namespace), key)] = copy.deepcopy(value)

    def delete(self, namespace, key):
        self.data.pop((tuple(namespace), key), None)

    def search(self, namespace_prefix, *a, limit: int = 10, offset: int = 0, **k):
        p = tuple(namespace_prefix)
        rows = [self.Item(ns, key, v) for (ns, key), v in sorted(self.data.items()) if ns[:len(p)] == p]
        return rows[offset:offset + limit]

    def list_namespaces(self, *a, **k):
        return sorted({ns for ns, _ in self.data})
