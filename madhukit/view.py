"""What the panel and the terminal show: one dict, built from the engine. Nothing here moves a step.

Two things here only look: `past()` lets a student read a step they already finished, because a Continue clicked too
fast must never lose what that step said (tester, 21 Nov). And the official tests, from the Commit step on, so what
GitHub will say is never a surprise.
"""

from __future__ import annotations

from madhukit import examples, nextup

_FIELDS = ("id", "kind", "title", "body", "cmd", "file", "at", "options", "goal", "prompt", "count", "ask", "gets", "gives", "approach", "where", "done")
_LOOK = ("kind", "title", "body", "cmd", "file", "at", "ask", "gets", "gives", "approach", "where", "done")


def official_key(e) -> tuple | None:  # noqa: ANN001
    """When the official tests should run, and on what: once the code steps are behind the student (a Git step, or every
    step done), again after each save. None before that. Madhu's loop starts the run; building the view never does."""
    s = e.step
    if e.pack and (e.finished or (s and s["kind"] == "git")):
        return (e.pack["code"], -1 if e.finished else e.p.step, e._saves)
    return None


def official_now(e) -> dict | None:  # noqa: ANN001
    return e.official.view() if official_key(e) else None


def build(e) -> dict:  # noqa: ANN001
    base = {"branch": e.branch, "msg": e.msg, "tone": e.tone, "flash": e.flash, "welcome": e.welcome, "mentor": e.mentor}
    if not e.pack:
        return {**base, **nextup.arrive(e)}
    out = {**base, "mode": "pack", "code": e.pack["code"], "title": e.pack["title"], "total": e.total,
           "index": min(e.p.step + 1, e.total), "line": e.line, "best": e.p.best, "rescue": e.rescue_msg,
           "where": e.pack.get("where", ""), "mission": e.pack["title"], "shown": len(e.p.shown),
           "outline": [{"t": s.get("title", ""), "k": s["kind"]} for s in e.pack["steps"]], "official": official_now(e)}
    s = e.step
    if s is None:
        # A finished mission must never be a dead end: once the next mission exists, say how to get to it.
        return {**out, "mode": "finished", "next": e.pack.get("next", "Go back to the portal."), "next_cmd": nextup.after(e)}
    step = {k: s[k] for k in _FIELDS if k in s}
    step["hints"] = s.get("hints", [])[: e.p.hints]
    step["hints_left"] = max(0, len(s.get("hints", [])) - e.p.hints)
    step["answered"] = e.p.answered
    step["reveal"] = e.reveal
    step["phase"] = e.p.phase
    step["chat"] = e.p.chat
    step["examples"] = try_table(e, s)
    step["stuck"] = s["kind"] in ("write", "break") and step["hints_left"] == 0 and e.p.attempts >= len(s.get("hints", [])) + 2
    step["can_show"] = bool(s.get("answer"))
    step["answer"] = s["answer"] if s.get("id") in e.p.shown else None
    return {**out, "step": step}


def try_table(e, s: dict) -> list[dict]:  # noqa: ANN001
    """The Try it table, worked out again only when the step changes or the student saves: it runs their code."""
    if not s.get("examples"):
        return []
    key = (e.pack["code"], e.p.step, e._saves)
    if key != e._ex_key:
        e._ex_key, e.examples = key, examples.run(e.root, s["examples"])
    return e.examples


def past(e, n: int) -> dict | None:  # noqa: ANN001
    """Step n (1 = the first) to read again, if the student already finished it. Read-only: progress never moves.
    A prediction shows its right answer, which the student has already seen; a code step shows the answer only if
    Madhu showed it before. None for a step not reached yet, so looking back never peeks ahead."""
    if not e.pack or not 1 <= n <= min(e.p.step, e.total):
        return None
    s = e.pack["steps"][n - 1]
    out = {k: s[k] for k in _LOOK if k in s}
    if s["kind"] == "predict":
        out["right"], out["explain"] = s.get("answer", ""), s.get("explain", "")
    if s.get("id") in e.p.shown and s.get("answer"):
        out["answer"] = s["answer"]
    return {"n": n, "total": e.total, "current": min(e.p.step + 1, e.total), "finished": e.finished, "step": out}
