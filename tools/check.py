#!/usr/bin/env python3
"""Format checks for the tournament schedules (ccue-tournament/1; cc-ue-core docs/tournaments.md).

Run from the repository root: python3 tools/check.py   (exit 1 and a list of problems if any file is wrong).
Each game folder holds index.json {"files": [...]} and the files it lists. The modules check the rest themselves
(scenario codes and options they know, the module version a schedule needs) and skip a schedule they cannot use.
"""
import json, os, re, sys

GAMES = ("CCN", "CCA", "CCM", "CCSB")
SIDES = ("TOP", "BOTTOM")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
problems = []

def bad(where, what):
    problems.append(f"{where}: {what}")

def https(where, v, what):
    if v is not None and not (isinstance(v, str) and v.startswith("https://")):
        bad(where, f"{what} must be an https address")

def check(game, name, d):
    w = f"{game}/{name}"
    if d.get("format") != "ccue-tournament/1":
        return bad(w, "format must be ccue-tournament/1")
    if d.get("game") != game:
        bad(w, f"game is {d.get('game')!r}, but the file is in the {game} folder")
    tid = d.get("id")
    if not tid or not re.match(r"^[A-Za-z0-9_-]{2,24}$", str(tid)):
        bad(w, "id missing, or not 2-24 letters, digits, - or _")
    elif name != f"{tid}.tournament.json":
        bad(w, f"file name must be {tid}.tournament.json")
    for k in ("name", "organiser"):
        if not str(d.get(k) or "").strip():
            bad(w, f"{k} missing")
    if d.get("updated") is not None and not DATE.match(str(d["updated"])):
        bad(w, "updated must be a date YYYY-MM-DD")
    host = d.get("host") or {}
    kind = host.get("idKind") or ("ccnet" if str(host.get("site", "")).lower() == "commandsandcolors.net" else "discord")
    if kind not in ("ccnet", "discord"):
        bad(w, f"host.idKind must be ccnet or discord, not {kind}")
    https(w, host.get("signup"), "host.signup")
    if host.get("signupCloses") is not None and not DATE.match(str(host["signupCloses"])):
        bad(w, "host.signupCloses must be a date YYYY-MM-DD")
    for k, v in (d.get("links") or {}).items():
        https(w, v, f"links.{k}")
    stages = d.get("structure") or []
    names = set()
    for p in d.get("players") or []:
        n = str(p.get("name") or "").strip()
        if not n:
            bad(w, "a player has no name")
        elif n in names:
            bad(w, f"player listed twice: {n}")
        names.add(n)
    rounds = set()
    for r in d.get("rounds") or []:
        rid = r.get("round")
        rw = f"{w} round {rid}"
        if not rid or rid in rounds:
            bad(rw, "round id missing or repeated")
        rounds.add(rid)
        if not str(r.get("scenario") or "").strip():
            bad(rw, "no scenario")
        st = r.get("stage", 0)
        if not isinstance(st, int) or st < 0 or st >= max(1, len(stages)):
            bad(rw, f"no stage {st}")
        for k in ("opens", "due"):
            if r.get(k) is not None and not DATE.match(str(r[k])):
                bad(rw, f"{k} must be a date YYYY-MM-DD")
        https(rw, r.get("page"), "page")
        for g, sd in (r.get("groupSides") or {}).items():
            if str(sd).upper() not in SIDES:
                bad(rw, f"side must be TOP or BOTTOM, not {sd}")
        for pr in r.get("pairs") or []:
            for k in ("a", "b"):
                v = str(pr.get(k) or "")
                if v not in names and not v.startswith("winner:") and not d.get("placeholder"):
                    bad(rw, f"unknown player {v!r}")
            g1 = (pr.get("game1") or {}).get("a")
            if g1 is not None and str(g1).upper() not in SIDES:
                bad(rw, f"side must be TOP or BOTTOM, not {g1}")
    for x in d.get("results") or []:
        xw = f"{w} result {x.get('round')} {x.get('a')} v {x.get('b')}"
        if x.get("round") not in rounds:
            bad(xw, "result for an unknown round")
        for k in ("a", "b"):
            if x.get(k) not in names:
                bad(xw, f"unknown player {x.get(k)!r}")
        for k in ("sides", "banners", "blocksLost"):
            if k in x and (not isinstance(x[k], list) or len(x[k]) != 2):
                bad(xw, f"{k} must list two values (player a, player b)")
        for sd in x.get("sides") or []:
            if str(sd).upper() not in SIDES:
                bad(xw, f"side must be TOP or BOTTOM, not {sd}")
    mode = (d.get("reporting") or {}).get("mode")
    if mode is not None and mode not in ("open", "sealed", "forum"):
        bad(w, f"reporting.mode must be open, sealed or forum, not {mode}")

def main():
    for game in GAMES:
        idx = os.path.join(game, "index.json")
        if not os.path.isfile(idx):
            bad(game, "no index.json")
            continue
        try:
            files = json.load(open(idx, encoding="utf-8")).get("files")
        except ValueError as e:
            bad(idx, f"not JSON: {e}")
            continue
        if not isinstance(files, list):
            bad(idx, 'must be {"files": [...]}')
            continue
        on_disk = {f for f in os.listdir(game) if f.endswith(".tournament.json")}
        for f in sorted(on_disk - set(files)):
            bad(game, f"{f} is not listed in index.json")
        ids = set()
        for f in files:
            if f not in on_disk:
                bad(idx, f"lists {f}, which is not in the folder")
                continue
            try:
                d = json.load(open(os.path.join(game, f), encoding="utf-8"))
            except ValueError as e:
                bad(f"{game}/{f}", f"not JSON: {e}")
                continue
            if d.get("id") in ids:
                bad(f"{game}/{f}", "id used twice")
            ids.add(d.get("id"))
            check(game, f, d)
    for other in sorted(os.listdir(".")):
        if os.path.isdir(other) and not other.startswith(".") and other not in GAMES + ("tools",):
            bad(other, "not a game folder (" + ", ".join(GAMES) + ")")
    if problems:
        print("\n".join(problems))
        print(f"{len(problems)} problem(s)")
        sys.exit(1)
    print("schedules: all OK")

if __name__ == "__main__":
    main()
