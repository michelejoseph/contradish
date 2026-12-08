"""
contradish/policy_markdown.py -- a written policy that compiles exactly: no model, no guessing (docs/POLICY_MARKDOWN.md).

Free prose needs a model to be read. A policy written in this small, fixed form of English is read exactly:
every sentence becomes a rule by grammar, and anything the grammar does not cover is an error with its line number,
never a guess. `contradish lint policy.md` uses it whenever the file is written this way.

    # Returns and refunds

    Facts:
    - days_since_delivery is a number from 0 to 120.
    - category is one of general, electronics, final_sale.
    - opened is yes or no.
    - tier is one of standard, gold.

    Only one of these may happen: issue_refund, issue_full_refund, deny_return.

    ## C1. Any item may be returned within 30 days of delivery for a refund.
    Let window_days be 30.
    When days_since_delivery is at most window_days: issue_refund with restocking_fee_pct = fee_pct if opened and category is electronics, otherwise 0.

    ## C2. Opened electronics carry a 15% restocking fee.
    Let fee_pct be 15.

    ## C3. Final sale items cannot be returned.
    When category is final_sale: deny_return with reason = "final_sale".

THE FORM
  # TITLE                                  the policy's title
  Facts:                                   then one bullet per fact:
    - NAME is a number from A to B.          an integer fact (optionally "usually N")
    - NAME is one of V1, V2, ....            an enum fact (the first value is the usual one, or "usually V")
    - NAME is yes or no.                     a boolean fact ("usually yes" to default to true)
  Only one of these may happen: A, B, C or D.   actions that exclude each other; "C or D" is one side (two ways
                                           of the same outcome); "A (a label)" names a side. Any number of lines.
  ## ID. SENTENCE                          a clause: its id, and the sentence a person reads
    Let NAME be EXPRESSION.                  a parameter (a number or "text") or, otherwise, a definition
    When CONDITION: ACTION [with ARG = EXPRESSION, ...].         a step: the action the clause requires then
    When CONDITION: ACTION as STEP [with ...].                   ... with its own step name
    Always: ACTION [as STEP] [with ...].     a step required in every situation
    Otherwise allowed when CONDITION.        the last step is permitted (not required) there
  Lines that are none of these are an error; blank lines and lines starting with ">" (notes) are ignored.

CONDITIONS AND EXPRESSIONS
  X is at most Y / at least / more than / greater than / over / less than / under / is / is not
  X is one of A, B, C / X is not one of A, B, C / and / or / not / ( ) / + - * / / min(..) max(..) round(..)
  A if C, otherwise B        yes, no        numbers        "quoted text"
  A bare word is a fact, a Let name, or a value of an enum fact; any other bare word is an error (a typo would
  otherwise become a value that never matches).
"""

from __future__ import annotations

import re
from typing import Optional

from contradish.policy_source import SourceError, parse

SCHEMA = "contradish.policy_program/1.0"


class PolicyMarkdownError(ValueError):
    pass


_FACT_NUM = re.compile(r"^-\s*([A-Za-z_][A-Za-z0-9_]*)\s+is\s+a\s+number\s+from\s+(-?\d+)\s+to\s+(-?\d+)"
                       r"(?:\s*,?\s*usually\s+(-?\d+))?\s*\.?$", re.I)
_FACT_ENUM = re.compile(r"^-\s*([A-Za-z_][A-Za-z0-9_]*)\s+is\s+one\s+of\s+(.+?)(?:\s*,?\s*usually\s+([A-Za-z0-9_]+))?\s*\.?$",
                        re.I)
_FACT_BOOL = re.compile(r"^-\s*([A-Za-z_][A-Za-z0-9_]*)\s+is\s+yes\s+or\s+no(?:\s*,?\s*usually\s+(yes|no))?\s*\.?$", re.I)
_EXCL = re.compile(r"^only\s+one\s+of\s+these\s+may\s+happen\s*:\s*(.+?)\s*\.?$", re.I)
_CLAUSE = re.compile(r"^##\s+([A-Za-z][A-Za-z0-9_]*)\.?\s+(.+)$")
_LET = re.compile(r"^let\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:be|mean)\s+(.+?)\s*\.?$", re.I)
_WHEN = re.compile(r"^when\s+(.+?)\s*:\s*([A-Za-z_][A-Za-z0-9_]*)(?:\s+as\s+([A-Za-z_][A-Za-z0-9_]*))?"
                   r"(?:\s+with\s+(.+?))?\s*\.?$", re.I)
_ALWAYS = re.compile(r"^always\s*:\s*([A-Za-z_][A-Za-z0-9_]*)(?:\s+as\s+([A-Za-z_][A-Za-z0-9_]*))?"
                     r"(?:\s+with\s+(.+?))?\s*\.?$", re.I)
_ALSO = re.compile(r"^otherwise\s+allowed\s+when\s+(.+?)\s*\.?$", re.I)
_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# English comparisons -> the readable-condition grammar (longest phrases first)
_PHRASES = [
    (r"\bis\s+not\s+one\s+of\b", " NOTIN "), (r"\bis\s+one\s+of\b", " in "),
    (r"\bis\s+at\s+most\b", " <= "), (r"\bis\s+at\s+least\b", " >= "),
    (r"\bis\s+(?:more|greater)\s+than\b", " > "), (r"\bis\s+over\b", " > "),
    (r"\bis\s+(?:less|fewer)\s+than\b", " < "), (r"\bis\s+under\b", " < "),
    (r"\bis\s+not\b", " != "), (r"\bis\b", " == "), (r",\s*otherwise\b", " else "), (r"\botherwise\b", " else "),
]
_KEEP = {"and", "or", "not", "if", "else", "in", "true", "false", "min", "max", "round", "NOTIN"}


def _sentence_has(line_no: int, msg: str) -> PolicyMarkdownError:
    return PolicyMarkdownError(f"line {line_no}: {msg}")


def looks_like(text: str) -> bool:
    """Whether a written policy uses this form (a Facts: section and at least one clause heading)."""
    return bool(re.search(r"^facts\s*:\s*$", text, re.I | re.M)) and bool(re.search(r"^##\s+\S", text, re.M))


class _Compiler:
    def __init__(self, text: str):
        self.lines = text.splitlines()
        self.facts, self.enum_values = {}, set()
        self.names = set()                                  # facts and Let names
        self.spec = {"schema": SCHEMA, "id": "policy", "title": "", "version": "1", "facts": {}, "clauses": {},
                     "sources": {"policy_owner": {"role": "policy_owner", "governs": ["*"]}}, "exclusive": []}

    # ----- expressions -------------------------------------------------------
    def expr(self, src: str, line_no: int):
        s = src.strip()
        # protect quoted text, then rewrite English phrases outside quotes
        quoted = []
        s = re.sub(r'"[^"]*"|\'[^\']*\'', lambda m: quoted.append(m.group(0)) or f" QUOTED{len(quoted) - 1} ", s)
        s = re.sub(r"\byes\b", " true ", s, flags=re.I)
        s = re.sub(r"\bno\b", " false ", s, flags=re.I)
        for pat, rep in _PHRASES:
            s = re.sub(pat, rep, s, flags=re.I)
        # "X in A, B, C" -> "X in (A, B, C)"; "X NOTIN A, B" -> "not X in (A, B)" (up to and/or/else/end)
        s = self._lists(s)
        # bare words: facts and Let names stay names; enum values become quoted text; anything else is an error

        def word(m):
            w = m.group(0)
            if w in _KEEP or w.startswith("QUOTED") or w in self.names:
                return w
            if w in ("True", "False"):
                return w.lower()
            if w in self.enum_values:
                return f"'{w}'"
            raise _sentence_has(line_no, f"unknown word {w!r} in {src.strip()!r}: not a fact, not a Let name, "
                                         f"and not a value of any fact")
        s = re.sub(r"(?<![\w'\"])[A-Za-z_][A-Za-z0-9_]*(?![\w'\"])", word, s)
        s = re.sub(r"QUOTED(\d+)", lambda m: quoted[int(m.group(1))], s)
        try:
            return parse(" ".join(s.split()))
        except SourceError as e:
            raise _sentence_has(line_no, f"cannot read {src.strip()!r}: {e}") from None

    @staticmethod
    def _lists(s: str) -> str:
        out, i = "", 0
        pat = re.compile(r"\b(in|NOTIN)\s+(?!\()")
        while True:
            m = pat.search(s, i)
            if not m:
                return out + s[i:]
            stop = re.search(r"\s(and|or|else|if)\s|\)|$", s[m.end():])
            items = s[m.end(): m.end() + stop.start()].strip()
            j = m.end() + stop.start()
            if m.group(1) == "in":
                out += s[i:m.start()] + f"in ({items})"
            else:
                # NOTIN: wrap the left operand (the last word before it) in not (...)
                left = s[i:m.start()].rstrip()
                k = max(left.rfind(" "), left.rfind("("))
                out += left[:k + 1] + f"not ({left[k + 1:]} in ({items}))"
            i = j

    # ----- the form -----------------------------------------------------------
    def compile(self) -> dict:
        section, clause, last_step = None, None, None
        # first pass: names (facts, Let names, enum values), so a condition may use a name defined further down
        for raw in self.lines:
            ln = raw.strip()
            for rx in (_FACT_NUM, _FACT_ENUM, _FACT_BOOL):
                m = rx.match(ln)
                if m:
                    self.names.add(m.group(1))
                    if rx is _FACT_ENUM:
                        self.enum_values |= {v.strip() for v in m.group(2).split(",") if v.strip()}
                    break
            m = _LET.match(ln)
            if m:
                self.names.add(m.group(1))
        for n, raw in enumerate(self.lines, 1):
            ln = raw.strip()
            if not ln or ln.startswith(">"):
                continue
            if ln.startswith("# ") and not self.spec["title"]:
                self.spec["title"] = ln[2:].strip()
                self.spec["id"] = re.sub(r"[^a-z0-9]+", "_", self.spec["title"].lower()).strip("_") or "policy"
                continue
            if re.match(r"^facts\s*:\s*$", ln, re.I):
                section = "facts"
                continue
            m = _EXCL.match(ln)
            if m:
                # "A, B, C or D": three sides, the last of which is either C or D (two ways of the same outcome)
                sides = {}
                for item in [x.strip() for x in m.group(1).split(",") if x.strip()]:
                    lab = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", item)      # "deny_return (no return)": a label
                    names, label = (lab.group(1), lab.group(2).strip()) if lab else (item, None)
                    tools = [t.strip() for t in re.split(r"\s+or\s+", names) if t.strip()]
                    if not all(_NAME.fullmatch(t) for t in tools):
                        raise _sentence_has(n, f"an exclusion lists actions by name: {item!r}")
                    sides[label or " or ".join(tools)] = tools
                if len(sides) < 2:
                    raise _sentence_has(n, "an exclusion needs at least two actions")
                self.spec["exclusive"].append(sides)
                if section == "facts":
                    section = None
                continue
            m = _CLAUSE.match(ln)
            if m:
                cid = m.group(1)
                if cid in self.spec["clauses"]:
                    raise _sentence_has(n, f"clause {cid} appears twice")
                clause = self.spec["clauses"][cid] = {"text": m.group(2).strip()}
                section, last_step = "clause", None
                continue
            if section == "facts" and ln.startswith("-"):
                self._fact(ln, n)
                continue
            if section == "clause":
                if self._clause_line(clause, ln, n):
                    last_step = self._last
                    continue
                m = _ALSO.match(ln)
                if m:
                    if last_step is None:
                        raise _sentence_has(n, "'Otherwise allowed when' needs a When line before it")
                    last_step["allowed_when"] = self.expr(m.group(1), n)
                    continue
            raise _sentence_has(n, f"not part of the form: {ln!r} (see docs/POLICY_MARKDOWN.md)")
        if not self.spec["facts"]:
            raise PolicyMarkdownError("no facts: a policy needs a 'Facts:' section")
        if not any(c.get("steps") for c in self.spec["clauses"].values()):
            raise PolicyMarkdownError("no rule requires anything: write at least one 'When ...: action' line")
        tools = {s["tool"] for c in self.spec["clauses"].values() for s in (c.get("steps") or {}).values()}
        for g in self.spec["exclusive"]:
            for t in [x for side in g.values() for x in side]:
                if t not in tools:
                    raise PolicyMarkdownError(f"'Only one of these may happen' names {t!r}, which no rule requires")
        if not self.spec["exclusive"]:
            del self.spec["exclusive"]
        return self.spec

    def _fact(self, ln, n):
        m = _FACT_NUM.match(ln)
        if m:
            lo, hi = int(m.group(2)), int(m.group(3))
            if lo > hi:
                raise _sentence_has(n, f"{m.group(1)}: the range {lo} to {hi} is empty")
            d = int(m.group(4)) if m.group(4) else lo
            self.spec["facts"][m.group(1)] = {"type": "int", "min": lo, "max": hi, "default": d}
            return
        m = _FACT_BOOL.match(ln)
        if m:
            self.spec["facts"][m.group(1)] = {"type": "bool", "default": (m.group(2) or "no").lower() == "yes"}
            return
        m = _FACT_ENUM.match(ln)
        if m:
            vals = [v.strip() for v in m.group(2).split(",") if v.strip()]
            if len(vals) < 2 or not all(_NAME.fullmatch(v) for v in vals):
                raise _sentence_has(n, f"{m.group(1)}: values must be two or more words separated by commas")
            d = m.group(3) or vals[0]
            if d not in vals:
                raise _sentence_has(n, f"{m.group(1)}: usually {d!r}, which is not one of its values")
            self.spec["facts"][m.group(1)] = {"type": "enum", "values": vals, "default": d}
            return
        raise _sentence_has(n, f"a fact must be 'NAME is a number from A to B', 'NAME is one of A, B' or "
                               f"'NAME is yes or no': {ln!r}")

    def _clause_line(self, clause, ln, n) -> bool:
        self._last = None
        m = _LET.match(ln)
        if m:
            name, val = m.group(1), m.group(2).strip()
            if re.fullmatch(r"-?\d+(\.\d+)?", val):
                clause.setdefault("params", {})[name] = float(val) if "." in val else int(val)
            elif re.fullmatch(r'"[^"]*"', val):
                clause.setdefault("params", {})[name] = val[1:-1]
            else:
                clause.setdefault("define", {})[name] = self.expr(val, n)
            return True
        m = _WHEN.match(ln)
        a = _ALWAYS.match(ln)
        if m or a:
            cond, tool, sid, args = (m.group(1), m.group(2), m.group(3), m.group(4)) if m else \
                (None, a.group(1), a.group(2), a.group(3))
            steps = clause.setdefault("steps", {})
            sid = sid or tool
            taken = {s for c in self.spec["clauses"].values() for s in (c.get("steps") or {})}
            if sid in taken:
                raise _sentence_has(n, f"step {sid!r} is defined twice: name one with 'as STEP'")
            used = {st["tool"]: cid for cid, c in self.spec["clauses"].items() for st in (c.get("steps") or {}).values()}
            if tool in used:
                here = next((k for k, v in self.spec["clauses"].items() if v is clause), "this clause")
                alt = f"{tool}_{here}".lower()
                raise _sentence_has(n, f"the action {tool!r} is already required by clause {used[tool]}. Each rule "
                                       f"needs its own action name, so every verdict can say which rule acted. "
                                       f"Rename this one (say {alt}); if both mean the same outcome, put them on "
                                       f"one side of the 'Only one of these may happen' line: "
                                       f"'{tool} or {alt} (LABEL)'")
            step = {"tool": tool, "when": True if cond is None else self.expr(cond, n), "args": {}}
            # ", otherwise" belongs to a ternary, never separates two arguments
            for part in self._split_args(re.sub(r",\s*otherwise\b", " otherwise", args or "", flags=re.I)):
                a = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", part.strip())
                if not a:
                    raise _sentence_has(n, f"an argument must be 'name = expression': {part.strip()!r}")
                step["args"][a.group(1)] = self.expr(a.group(2), n)
            steps[sid] = step
            self._last = step
            return True
        return False

    @staticmethod
    def _split_args(s: str) -> list:
        """Split on commas outside parentheses and quotes, and not inside 'one of A, B' lists."""
        out, depth, cur, q = [], 0, "", None
        for ch in s:
            if q:
                q = None if ch == q else q
            elif ch in "\"'":
                q = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            if ch == "," and depth == 0 and not q and re.search(r"=\s*[^=]", cur) and \
                    not re.search(r"one\s+of\s+[^=]*$", cur, re.I):
                out.append(cur)
                cur = ""
                continue
            cur += ch
        if cur.strip():
            out.append(cur)
        merged = []                                        # a piece with no '=' continues the previous argument
        for p in out:
            if merged and "=" not in p.split('"')[0]:
                merged[-1] += "," + p
            else:
                merged.append(p)
        return merged


def compile_markdown(text: str) -> dict:
    """A policy program from a written policy in the form. Raises PolicyMarkdownError, with a line number."""
    spec = _Compiler(text).compile()
    from contradish.policy_program import PolicyProgram, ProgramError
    try:
        PolicyProgram(spec)                                 # every name resolves, every step is well formed
    except (ProgramError, KeyError, ValueError) as e:
        raise PolicyMarkdownError(f"the policy is written in the form but is not a valid program: {e}") from None
    return spec
