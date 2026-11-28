"""skills_index.py — lets Jarvis's fast lane and the village crew use Spike's Claude skills (~/.claude/skills).

Plain English: each skill is a written "how to do this job well" guide. When a question clearly matches one,
we hand the AI a trimmed copy of that single guide. Small talk or weak matches add nothing (saves tokens).
The Claude lane already loads skills by itself; Shadow never sees any of this.
"""
import json, re, time
from pathlib import Path

SKILLS_DIR = Path.home() / ".claude" / "skills"
DEV_ONLY = {"ai-village-playbook"}  # developer rules, not for everyday answers
PAID = {"scroll-cinematic": "This skill uses PAID Higgsfield credits. Do not generate anything; ask Spike first and offer a free alternative."}
# Everyday words -> the pack they belong to.
SYNONYMS = {
    "crypto": "bitcoin btc ethereum eth solana sol coin coins token tokens altcoin defi memecoin nft blockchain onchain wallet".split(),
    "trade": "stock stocks ticker tickers share shares equity earnings options portfolio nasdaq dow invest investing investment nvda aapl tsla spy etf dividend".split(),
    "recruit": "hire hiring candidate candidates resume resumes cv interview interviews recruiter recruiting job jd salary offer onboarding employee".split(),
    "ads": "ad advert advertising campaign campaigns marketing facebook meta instagram tiktok google ppc cpc cpm funnel hook hooks copy creative landing".split(),
    "scroll": "scroll cinematic parallax animation gsap interactive hero".split(),
}
STOP = set("a an the and or but to of for in on at by with from is are was be it this that my me i you your we our can could would will do does did how what why when who which please tell show give make get some any about into".split())
DEEP = re.compile(r"\b(full|deep|complete|comprehensive|thorough|in[- ]depth)\b", re.I)
_cache = {"t": 0.0, "items": []}


def _stem(w):
    return w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w


def _load():
    if time.time() - _cache["t"] < 60 and _cache["items"]:
        return _cache["items"]
    items = []
    for p in sorted(SKILLS_DIR.glob("*/SKILL.md")):
        try:
            t = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        fm = re.match(r"---\n(.*?)\n---\n?", t, re.S)
        if not fm:
            continue
        meta, body = fm.group(1), t[fm.end():]
        name = (re.search(r"^name:\s*(.+)$", meta, re.M) or [None, p.parent.name])[1].strip()
        desc = (re.search(r"^description:\s*(.+)$", meta, re.M) or [None, ""])[1].strip()
        try:
            desc = json.loads(desc) if desc.startswith('"') else desc.strip("'")
        except ValueError:
            desc = desc.strip('"')
        if name in DEV_ONLY:
            continue
        parts = {_stem(x) for x in name.lower().split("-")}
        words = {_stem(w) for w in re.findall(r"[a-z]{3,}", desc.lower())} - STOP
        items.append({"name": name, "desc": desc, "body": body, "parts": parts, "words": words, "pack": name.split("-")[0]})
    _cache.update(t=time.time(), items=items)
    return items


def _terms(q):
    ws = [_stem(w) for w in re.findall(r"[a-z0-9]+", (q or "").lower()) if w not in STOP]
    extra = [pack for pack, syn in SYNONYMS.items() if any(w in syn or _stem(w) in syn for w in ws)]
    return set(ws) | set(extra)


def best(q, max_words=900):
    """Return (name, guide_text) for the one skill that clearly fits q, else None."""
    terms = _terms(q)
    if not terms:
        return None
    scored = []
    for s in _load():
        name_hits = len(terms & s["parts"])
        if not name_hits and s["name"] not in (q or "").lower():
            continue
        score = name_hits * 4 + len(terms & s["words"])
        scored.append((score, s))
    if not scored:
        return None
    scored.sort(key=lambda x: -x[0])
    score, s = scored[0]
    if score < 5:
        return None
    # Everyday use: prefer the cheap "quick" skill over 5-subagent orchestrators unless Spike asks for a full/deep job.
    heavy = s["name"] in ("ads", "crypto", "trade", "recruit") or s["name"].endswith(("-analyze", "-strategy")) or "parallel subagents" in s["desc"].lower()
    if heavy and not DEEP.search(q or ""):
        quick = next((x for x in _load() if x["name"] == f"{s['pack']}-quick"), None)
        if quick:
            s = quick
    words = s["body"].split()
    guide = " ".join(words[:max_words]) + (" …(trimmed)" if len(words) > max_words else "")
    if s["name"] in PAID:
        guide = PAID[s["name"]] + "\n\n" + guide
    return s["name"], guide


def prompt_block(q, max_words=900):
    """Text to put in front of a prompt, or '' when no skill fits."""
    hit = best(q, max_words)
    if not hit:
        return ""
    name, guide = hit
    return (f"SKILL GUIDE '{name}' — follow its method and output format. You have no live web or tools in this lane: "
            f"use what you know, say clearly which live data you would need, and never invent figures.\n{guide}\n\n")


def list_skills():
    groups = {}
    for s in _load():
        groups.setdefault(s["pack"], []).append(s["name"])
    return groups
