"""Long-term memory via mem0 + Chroma (typed entries, budgeted inject)."""

from __future__ import annotations

import logging
import os
import re
import threading
import time
from contextvars import ContextVar
from datetime import datetime, timezone
from typing import Any

from celestia_core.config import get

_log = logging.getLogger("celestia.memory")

# Provenance of the memory/graph entries injected by the most recent build_context
# call, for the "why did you say that?" UI. Stored in a ContextVar so it travels
# with the current turn (one per request context) without changing run_turn's
# signature; the chat layer drains it after the turn via take_last_provenance().
_last_provenance: ContextVar[list[dict[str, Any]] | None] = ContextVar(
    "celestia_last_provenance", default=None
)


def take_last_provenance() -> list[dict[str, Any]]:
    """Return and clear the provenance recorded by the last build_context call."""
    prov = _last_provenance.get() or []
    _last_provenance.set(None)
    return prov

from skills.memory.last_session import context_block as last_session_block, is_greeting
from skills.memory.types import (
    DEFAULT_KIND,
    ORIGIN_UNKNOWN,
    MemoryKind,
    normalize_kind,
    normalize_origin,
    trust_policy,
)

_memory = None
_lock = threading.Lock()

# Instruction entries change rarely — cache them to avoid a full get_all_entries
# scan on every conversation turn.
_INSTRUCTION_CACHE: dict[str, tuple[float, list[dict[str, Any]]]] = {}
_INSTRUCTION_CACHE_TTL = 60.0  # seconds


def _get_cached_instructions(user_id: str) -> list[dict[str, Any]]:
    now = time.monotonic()
    cached = _INSTRUCTION_CACHE.get(user_id)
    if cached and now - cached[0] < _INSTRUCTION_CACHE_TTL:
        return cached[1]
    all_entries = get_all_entries(user_id, limit=100)
    instructions = [e for e in all_entries if e["kind"] == "instruction" and not e["quarantined"]]
    _INSTRUCTION_CACHE[user_id] = (now, instructions)
    return instructions


def _invalidate_instruction_cache(user_id: str | None = None) -> None:
    if user_id:
        _INSTRUCTION_CACHE.pop(user_id, None)
    else:
        _INSTRUCTION_CACHE.clear()


def _get_memory():
    global _memory
    if _memory is None:
        with _lock:
            if _memory is None:
                # mem0 reads this once, at import, and defaults to sending usage
                # events to PostHog. setdefault: an explicit env/.env value wins.
                os.environ.setdefault("MEM0_TELEMETRY", "False")
                from mem0 import Memory
                from pathlib import Path
                from celestia_core.config import ROOT, get

                host = get("llm.host", "http://127.0.0.1:11434").rstrip("/")
                embed_model = get("llm.embed_model", "nomic-embed-text")
                chat_model = get("llm.chat_model", "llama3.2:3b")
                chroma_path = str(ROOT / "data" / "memory" / "chroma")

                _memory = Memory.from_config(
                    {
                        "embedder": {
                            "provider": "ollama",
                            "config": {
                                "model": embed_model,
                                "ollama_base_url": host,
                            },
                        },
                        "vector_store": {
                            "provider": "chroma",
                            "config": {
                                "collection_name": "celestia_memories",
                                "path": chroma_path,
                            },
                        },
                        "llm": {
                            "provider": "ollama",
                            "config": {
                                "model": chat_model,
                                "ollama_base_url": host,
                            },
                        },
                    }
                )
                _repair_float_timestamps(_memory)
    return _memory


def _now_iso() -> str:
    """UTC ISO-8601 timestamp. mem0 keeps metadata in the same payload as its own
    ``created_at``/``updated_at`` fields and parses them as ISO strings on read
    (mem0 >= 1.0.11), so a float here breaks every get_all/search."""
    return datetime.now(timezone.utc).isoformat()


def _scope(user_id: str) -> dict[str, Any]:
    """Entity scope for mem0 2.x reads (top-level ``user_id=`` is rejected).

    Cap reads with ``top_k=``: mem0 2.x silently ignores ``limit=`` and returns
    its default of 20."""
    return {"filters": {"user_id": user_id}}


def _repair_float_timestamps(memory: Any) -> None:
    """One-time fix for entries written with ``created_at = time.time()``: rewrite
    float created_at/updated_at as ISO strings so mem0 can read them back.
    Idempotent and best-effort — touches only rows that still hold floats."""
    try:
        col = memory.vector_store.collection
        rows = col.get(include=["metadatas"])
    except Exception as e:
        _log.error("memory timestamp repair: could not read collection: %s", e)
        return
    ids, metas = [], []
    for mid, meta in zip(rows.get("ids") or [], rows.get("metadatas") or []):
        if not isinstance(meta, dict):
            continue
        fixed = dict(meta)
        for key in ("created_at", "updated_at"):
            if isinstance(fixed.get(key), (int, float)) and not isinstance(fixed.get(key), bool):
                fixed[key] = datetime.fromtimestamp(float(fixed[key]), timezone.utc).isoformat()
        if fixed != meta:
            ids.append(mid)
            metas.append(fixed)
    if not ids:
        return
    try:
        col.update(ids=ids, metadatas=metas)
        print(f"[memory] repaired timestamps on {len(ids)} entries")
    except Exception as e:
        _log.error("memory timestamp repair: update failed: %s", e)


def _extract_text(item: dict) -> str:
    return (item.get("memory") or item.get("text") or "").strip()


def _extract_kind(item: dict) -> MemoryKind:
    meta = item.get("metadata") or {}
    if isinstance(meta, dict):
        return normalize_kind(meta.get("kind"))
    return DEFAULT_KIND


def _parse_ts(ts: Any) -> float:
    if not ts:
        return 0.0
    try:
        from datetime import datetime

        if isinstance(ts, (int, float)):
            return float(ts)
        dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        return dt.timestamp()
    except (ValueError, TypeError):
        return 0.0


def _extract_updated(item: dict) -> float:
    return _parse_ts(item.get("updated_at") or item.get("created_at"))


def _extract_importance(item: dict) -> float:
    from skills.memory.ranking import default_importance

    meta = item.get("metadata") or {}
    if isinstance(meta, dict) and meta.get("importance") is not None:
        try:
            return float(meta["importance"])
        except (TypeError, ValueError):
            pass
    return default_importance(_extract_kind(item))


def _extract_created(item: dict) -> float:
    meta = item.get("metadata") or {}
    if isinstance(meta, dict) and meta.get("created_at") is not None:
        ts = _parse_ts(meta.get("created_at"))
        if ts:
            return ts
    return _extract_updated(item)


def _entry_from_item(item: dict) -> dict[str, Any]:
    meta = item.get("metadata") or {}
    if not isinstance(meta, dict):
        meta = {}
    entry = {
        "id": item.get("id", ""),
        "text": _extract_text(item),
        "kind": _extract_kind(item),
        "updated_at": _extract_updated(item),
        "importance": _extract_importance(item),
        "created_at": _extract_created(item),
        "origin": normalize_origin(meta.get("origin")) if meta.get("origin") else ORIGIN_UNKNOWN,
        "quarantined": bool(meta.get("quarantined")),
    }
    if meta.get("requested_kind"):
        entry["requested_kind"] = normalize_kind(str(meta.get("requested_kind")))
    return entry


def get_all_entries(user_id: str, limit: int = 100) -> list[dict[str, Any]]:
    m = _get_memory()
    try:
        raw = m.get_all(**_scope(user_id), top_k=limit)
        items = raw.get("results", raw) if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            return []
        out = [_entry_from_item(it) for it in items if _extract_text(it)]
        out.sort(key=lambda e: e["updated_at"], reverse=True)
        return out
    except Exception as e:
        _log.error("memory get_all failed: %s", e)
        return []


def add(
    content: str,
    user_id: str = "default",
    *,
    kind: str | MemoryKind = DEFAULT_KIND,
    infer: bool = False,
    importance: float | None = None,
    origin: str = ORIGIN_UNKNOWN,
    untrusted: bool = False,
    quarantined: bool | None = None,
) -> dict[str, Any]:
    """Write one memory.

    ``origin`` records where it came from (``types.normalize_origin``).
    ``untrusted=True`` (the text reached the model from a file, web page,
    clipboard, screen or MCP server) applies ``types.trust_policy``: stored as a
    quarantined fact, never an instruction, never injected until the user
    approves it. ``quarantined`` overrides the policy explicitly — used when the
    *user* approves or edits an entry on the Memory page.
    """
    from skills.memory.ranking import default_importance
    from skills.memory.scrub import scrub_for_storage

    m = _get_memory()
    requested = normalize_kind(str(kind))
    k, q = trust_policy(requested, untrusted=untrusted)
    if quarantined is not None:
        k, q = (requested, False) if not quarantined else ("fact", True)
    # Universal backstop: strip secrets before they ever reach the vector store
    # (covers consolidation, the memory_save tool, and pin-to-memory alike).
    content = scrub_for_storage(content)
    imp = float(importance) if importance is not None else default_importance(k)
    metadata: dict[str, Any] = {
        "kind": k,
        "importance": imp,
        "created_at": _now_iso(),
        "origin": normalize_origin(origin),
        "quarantined": q,
    }
    if q and requested != k:
        metadata["requested_kind"] = requested
    result = m.add(content, user_id=user_id, metadata=metadata, infer=infer)
    if k == "instruction":
        _invalidate_instruction_cache(user_id)
    return result


def get_entries_by_kind(user_id: str, kind: str, limit: int = 50) -> list[dict[str, Any]]:
    k = normalize_kind(kind)
    return [e for e in get_all_entries(user_id, limit) if e["kind"] == k]


_ASSISTANT_MARKERS = re.compile(
    r"\b(i am|i'm)\s+(celestia|atlas|your assistant|an ai)\b|"
    r"\b(celestia|atlas)\s+(said|replied|assistant)\b",
    re.I,
)


def _should_skip_memory(text: str) -> bool:
    t = text.strip()
    if not t or len(t) < 4:
        return True
    if _ASSISTANT_MARKERS.search(t):
        return True
    low = t.lower()
    if low.startswith(("celestia ", "atlas ", "the assistant ")):
        return True
    return False


def add_json(
    content: str,
    user_id: str = "default",
    kind: str = DEFAULT_KIND,
    *,
    origin: str = ORIGIN_UNKNOWN,
    untrusted: bool = False,
) -> str:
    try:
        add(content, user_id, kind=kind, origin=origin, untrusted=untrusted)
        if untrusted:
            return (
                "Saved for the user's review, not as a live memory: this turn read untrusted "
                "content (a file, web page, clipboard or tool output), so it stays quarantined "
                f"until the user approves it on the Memory page: {content[:80]}"
            )
        return f"Saved ({normalize_kind(kind)}): {content[:80]}"
    except Exception as e:
        return f"Memory save failed: {e}"


def search(
    query: str, user_id: str = "default", limit: int = 5, *, include_quarantined: bool = False
) -> list[dict]:
    """Semantic search. Quarantined entries are excluded unless asked for —
    they must never reach the model's context before the user approves them."""
    m = _get_memory()
    scope = _scope(user_id)
    if not include_quarantined:
        # Filter in the query, so quarantined matches can't use up the top_k slots.
        # "ne True", not "eq False": older entries have no quarantined key.
        scope["filters"]["quarantined"] = {"ne": True}
    try:
        raw = m.search(query, **scope, top_k=limit)
        items = raw.get("results", raw) if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            return []
        out = [_entry_from_item(it) for it in items if _extract_text(it)]
        # Second safety layer, in case the store ignores the filter.
        return out if include_quarantined else [e for e in out if not e["quarantined"]]
    except Exception as e:
        _log.error("memory search failed: %s", e)
        return []


def search_json(query: str, user_id: str = "default") -> str:
    hits = search(query, user_id)
    if not hits:
        return "No matching memories."
    lines = [f"- [{h['kind']}] {h['text']}" for h in hits[:10]]
    return "Relevant memories:\n" + "\n".join(lines)


def delete_by_id(memory_id: str) -> str:
    m = _get_memory()
    try:
        m.delete(memory_id)
        _invalidate_instruction_cache()
        return "Deleted."
    except Exception as e:
        return f"Delete failed: {e}"


def delete_matching(user_id: str, match_text: str) -> str:
    needle = match_text.lower()
    removed = 0
    for entry in get_all_entries(user_id, limit=200):
        if needle in entry["text"].lower():
            delete_by_id(entry["id"])
            removed += 1
    return f"Removed {removed} matching memories." if removed else "No matching memories found."


def edit_json(memory_id: str, new_text: str, user_id: str = "default", kind: str | None = None) -> str:
    return update_entry(memory_id, text=new_text, kind=kind)


def clear_all(user_id: str = "default") -> str:
    entries = get_all_entries(user_id, limit=500)
    n = 0
    for e in entries:
        try:
            _get_memory().delete(e["id"])
            n += 1
        except Exception:
            pass
    _invalidate_instruction_cache(user_id)
    return f"Cleared {n} memories."


def _known_user_ids() -> list[str]:
    return [
        get("memory.user_id", "default"),
        "atlas_user",
        "default",
    ]


def _find_entry(memory_id: str) -> tuple[str | None, dict[str, Any] | None]:
    """Locate the (user_id, entry) owning a memory id in a single pass per user."""
    m = _get_memory()
    for uid in _known_user_ids():
        try:
            raw = m.get_all(**_scope(uid), top_k=200)
            items = raw.get("results", raw) if isinstance(raw, dict) else raw
            if isinstance(items, list):
                for it in items:
                    if it.get("id") == memory_id and _extract_text(it):
                        return uid, _entry_from_item(it)
        except Exception:
            continue
    return None, None


def update_entry(
    memory_id: str,
    *,
    text: str | None = None,
    kind: str | None = None,
    user_id: str | None = None,
    approve: bool = False,
) -> str:
    """Edit text/kind, or ``approve=True`` to lift quarantine (restoring the
    kind the writer originally asked for unless ``kind`` says otherwise).
    Origin is preserved; a quarantined entry stays quarantined through edits."""
    # Resolve the entry. With a known user_id, one scan finds it; otherwise
    # _find_entry locates the owning user and entry together in a single pass.
    if user_id:
        entry = next(
            (e for e in get_all_entries(user_id, 200) if e["id"] == memory_id), None
        )
        uid = user_id if entry else None
    else:
        uid, entry = _find_entry(memory_id)
    if not uid or not entry:
        return "Memory not found."

    new_text = (text or entry["text"]).strip()
    if approve:
        new_kind = normalize_kind(kind) if kind else entry.get("requested_kind") or entry["kind"]
    else:
        new_kind = normalize_kind(kind) if kind else entry["kind"]
    quarantine_after = False if approve else entry.get("quarantined", False)
    if quarantine_after:
        new_kind = "fact"  # quarantined entries are facts until approved
    m = _get_memory()

    # In-place text update is atomic — no window where the memory is deleted but
    # not yet re-added. A kind or quarantine change touches metadata (not
    # updatable in place), so it still requires a rewrite.
    if new_kind == entry["kind"] and not approve and hasattr(m, "update"):
        try:
            m.update(memory_id, text=new_text)
            _invalidate_instruction_cache(uid)
            return "Updated."
        except Exception:
            return "Update failed."

    try:
        m.delete(memory_id)
    except Exception:
        pass
    add(new_text, uid, kind=new_kind, origin=entry.get("origin", ORIGIN_UNKNOWN), quarantined=quarantine_after)
    _invalidate_instruction_cache(uid)
    return "Approved." if approve else "Updated."


def format_list(user_id: str = "default", *, kind: str | None = None) -> str:
    # Model-facing (memory_list tool): quarantined entries stay out of context.
    entries = [e for e in get_all_entries(user_id, limit=50) if not e["quarantined"]]
    if kind:
        k = normalize_kind(kind)
        entries = [e for e in entries if e["kind"] == k]
    if not entries:
        return "No memories stored yet."
    lines = [f"- [{e['kind']}] {e['text'][:120]}" for e in entries[:25]]
    return "Stored memories:\n" + "\n".join(lines)


def _dedupe_lines(lines: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for line in lines:
        key = re.sub(r"\s+", " ", line.lower().strip())
        if key and key not in seen:
            seen.add(key)
            out.append(line)
    return out


def build_context(query: str, user_id: str = "default") -> str:
    """Budgeted memory block injected into each turn.

    Per-turn cost: one vector search (Chroma) + cached instruction lookup.
    The old approach did get_all_entries (100-row scan) + search every turn;
    instructions are now served from a 60-second in-process cache instead.
    """
    _last_provenance.set(None)
    if not get("memory.enabled", True):
        return ""

    mode = get("memory.inject", "always_budgeted")
    if mode == "off":
        return ""

    max_lines = int(get("memory.inject_max_lines", 8))
    max_chars = int(get("memory.inject_max_chars", 1200))

    if mode == "smart" and not _needs_memory_smart(query):
        return ""

    lines: list[str] = []
    seen: set[str] = set()
    prov: list[dict[str, Any]] = []

    if is_greeting(query):
        block = last_session_block()
        if block:
            lines.append(block)
            seen.add(block)

    # Pinned instructions — served from cache, no full scan per turn
    for e in _get_cached_instructions(user_id)[:2]:
        line = f"[instruction] {e['text']}"
        if line not in seen:
            lines.append(line)
            seen.add(line)
            prov.append(
                {
                    "id": str(e.get("id") or ""),
                    "kind": "instruction",
                    "text": str(e["text"])[:240],
                    "source": "memory",
                    "origin": e.get("origin", ORIGIN_UNKNOWN),
                    "_line": line,
                }
            )

    # Semantic search covers facts, tasks, summaries, and relevant instructions.
    # Blend similarity with importance + recall + recency so one-off lookups sink
    # and genuinely useful memories float up; bump access stats on what we inject.
    if query.strip():
        hits = search(query, user_id, limit=6)
        if get("memory.ranking.enabled", True):
            try:
                from skills.memory.ranking import rank_order

                hits = rank_order(hits)
            except Exception:
                pass
        for h in hits[:4]:
            line = f"[{h['kind']}] {h['text']}"
            if line not in seen:
                lines.append(line)
                seen.add(line)
                prov.append(
                    {
                        "id": str(h.get("id") or ""),
                        "kind": str(h.get("kind") or "fact"),
                        "text": str(h["text"])[:240],
                        "source": "memory",
                        "origin": h.get("origin", ORIGIN_UNKNOWN),
                        "_line": line,
                    }
                )
        # NOTE: recall is bumped *after* dedupe/truncation below, and only for
        # memories genuinely relevant to the query — vector search returns the
        # top-k for any query, so counting every injected hit would inflate
        # recall on memories that were not actually recalled.

    # Feature 10 — structural recall: walk the knowledge graph from entities
    # named in the query and inject connected facts (hybrid with similarity).
    # Off by default; entity resolution is alias lookups, no LLM on the hot path.
    if get("memory.graph.enabled", False) and query.strip():
        try:
            from skills.memory import graph_store as _graph

            hops = int(get("memory.graph.walk_hops", 2))
            for ln in _graph.recall_from_text(query, hops=hops, max_lines=4):
                line = f"[graph] {ln}"
                if line not in seen:
                    lines.append(line)
                    seen.add(line)
                    prov.append(
                        {
                            "id": "",
                            "kind": "graph",
                            "text": str(ln)[:240],
                            "source": "graph",
                            "_line": line,
                        }
                    )
        except Exception:
            pass

    lines = _dedupe_lines(lines)[:max_lines]
    if not lines:
        return ""

    # Record provenance for only the entries whose line survived dedupe/truncation,
    # in injected order. Drop the internal "_line" tracking key before exposing.
    surviving = set(lines)
    kept: list[dict[str, Any]] = []
    for p in prov:
        if p.pop("_line", None) in surviving:
            kept.append(p)
    _last_provenance.set(kept)

    # Bump recall only for surviving memory entries that are lexically relevant to
    # the query — so a memory injected purely by weak vector similarity (the user's
    # "it counted something I didn't recall" case) doesn't accrue a phantom recall.
    if get("memory.ranking.enabled", True):
        recall_ids = [
            p["id"]
            for p in kept
            if p["source"] == "memory" and p["id"] and _recall_relevant(query, p["text"])
        ]
        if recall_ids:
            try:
                from skills.memory.ranking import bump_recall

                bump_recall(recall_ids)
            except Exception:
                pass

    body = "Relevant context from memory:\n" + "\n".join(f"- {ln}" for ln in lines)
    if len(body) > max_chars:
        body = body[: max_chars - 3] + "..."
    return body


# Common words that should never, on their own, make a memory count as "recalled".
_RECALL_STOPWORDS = frozenset(
    {
        "the", "and", "for", "are", "you", "your", "with", "what", "that", "this",
        "have", "was", "were", "can", "did", "does", "about", "from", "they", "them",
        "his", "her", "she", "him", "our", "out", "got", "get", "had", "has", "how",
        "why", "who", "when", "where", "which", "would", "could", "should", "tell",
        "know", "like", "want", "need", "make", "made", "just", "now", "then", "there",
    }
)


def _content_terms(text: str) -> set[str]:
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if len(t) >= 3 and t not in _RECALL_STOPWORDS}


def _recall_relevant(query: str, memory_text: str) -> bool:
    """True if query and memory share a meaningful content word.

    Used to gate recall counting: a memory injected by vector similarity only
    counts as *recalled* when it lexically overlaps the user's query, so phantom
    counts on tangentially-similar memories are avoided.
    """
    q = _content_terms(query)
    if not q:
        return False
    return bool(q & _content_terms(memory_text))


def _needs_memory_smart(query: str) -> bool:
    q = query.strip().lower()
    if is_greeting(q):
        return True
    if len(q) < 4:
        return False
    triggers = (
        "remember",
        "recall",
        "last time",
        "you know",
        "my name",
        "about me",
        "what did",
        "when did",
        "schedule",
        "usually",
        "prefer",
    )
    return any(t in q for t in triggers)
