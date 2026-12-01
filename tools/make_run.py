"""Builds the plan to 31 Jan (src/05b-the-run-plan.part) from the 2 Dec handoff.

One row per piece of work: a day (or none: "the list"), a workstream, minutes and a title.
The page stores these in plan/run; everything in it can be moved, ticked, added or dropped.
Run: python3 tools/make_run.py  (also prints each day's load against its budget)
"""
import json, datetime as dt, pathlib, sys

# budgets in minutes of plan work, by day kind (a test paper's own 3 h is on top)
BUDGET = {"normal": 570, "gstest": 390, "essay": 390, "centre": 120, "travel": 180, "light": 330, "off": 0}
KIND = {}
for d in ["2026-12-02", "2026-12-03", "2026-12-08", "2026-12-11", "2026-12-17", "2027-01-05"]: KIND[d] = "gstest"
for d in ["2027-01-06", "2027-01-07"]: KIND[d] = "essay"
for d in ["2026-12-13", "2026-12-20", "2026-12-27", "2027-01-03"]: KIND[d] = "centre"
for d in ["2026-12-28", "2027-01-04"]: KIND[d] = "travel"
for d in ["2027-01-10", "2027-01-17"]: KIND[d] = "light"
for d in ["2027-01-30", "2027-01-31"]: KIND[d] = "off"

ITEMS = []
def it(d, ws, mins, t, **kw):
    ITEMS.append(dict(d=d, ws=ws, min=mins, t=t, **kw))

D = lambda m, day: ("2026-12-%02d" % day) if m == 12 else ("2027-01-%02d" % day)

# ---- December: Mains, one paper at a time. "flex" = takes whatever the day's budget leaves ----
CA_MONTH = {**{d: "May (50 pages left)" for d in range(2, 6)}, **{d: "June" for d in range(6, 15)},
            **{d: "July" for d in range(15, 24)}, **{d: "August" for d in range(24, 32)}}
def ca_dec(day, mins=60):
    it(D(12, day), "ca", mins, "CA notes: %s, about %d pages" % (CA_MONTH[day], round(15 * mins / 60)), learn=True)
def law(d, mins=60, t=None):
    """Law time goes only on days that carry a Law topic (LAW_SCHED below); other days' Law hour goes to the main work"""
    if t: it(d, "law", mins, t)
def wr(d):
    it(d, "write", 30, "Answer writing: 3 questions, compared with a topper's copy")
GS_BY = [("2026-12-03", "2026-12-03"), ("2026-12-13", "2026-12-13"), ("2026-12-20", "2026-12-20"), ("2026-12-27", "2026-12-27"), ("2027-01-05", "2027-01-05")]
def gs(d, t, learn=True, mins="flex"):
    by = next(b for upto, b in GS_BY if d <= upto)   # GS work is worth doing only before its paper
    it(d, "gs", mins, t, learn=learn, by=by)

# 2 Dec: GS2 part 2 at 2:30
gs(D(12, 2), "Revise for GS2 part 2 (topics 10, 12–20), before the paper", learn=False, mins=240)
gs(D(12, 2), "GS4 topics 4–5, after the paper", mins=90)
ca_dec(2, 30); law(D(12, 2), 30)
# 3 Dec: GS4 part 1 at 2:30
gs(D(12, 3), "GS4 topic 8 (case studies), then revise topics 1, 2, 4, 5 before the paper", learn=False)
ca_dec(3, 30); law(D(12, 3), 30)
DEC_NORMAL = {
    4: "GS1 topic 1: art and culture",
    5: "GS1 topics 1–2: art and culture, then modern history",
    6: "GS1 topic 2: modern history",
    7: "GS1 topics 3–4: post-independence India, world history",
    9: "GS1 topic 5: Indian society",
    10: "GS1 topic 6: physical geography",
    12: "GS1 revision and map practice (pack for Delhi tonight)",
    15: "GS2 topics 5–9",
    16: "GS2 topics 10–12, then revise 1–9",
    18: "GS2 topics 13–20 (IR from your own notes)",
    22: "GS3 topics 4–10",
    23: "GS3 topics 11–13 (science and technology)",
    24: "GS3 topics 14–15 (environment, disaster management)",
    25: "GS3 topics 16–20 (security)",
    26: "GS3 revision and the carry-forward points (if Delhi GS3 is on 26 Dec, this becomes the travel day)",
    29: "GS4 topics 1–2 (second reading)",
    30: "GS4 topics 3–5",
    31: "GS4 topics 6–7",
}
for day, t in DEC_NORMAL.items():
    gs(D(12, day), t, learn=not t.startswith("GS1 revision") and not t.startswith("GS3 revision"))
    ca_dec(day); wr(D(12, day))
    if day not in (7, 9): law(D(12, day))
law(D(12, 6), 60, "Law: compare Duet's topic 6 answer matrix with your own")
# paper days
gs(D(12, 8), "GS1 topic 4: world history, then revise topics 1–3 before GS1 part 1", learn=False); ca_dec(8, 30); law(D(12, 8), 30)
gs(D(12, 11), "GS1 topics 7–8: resources, geophysical phenomena; revise 5–6 before GS1 part 2", learn=False); ca_dec(11, 30); law(D(12, 11), 30)
gs(D(12, 17), "Revise GS2 topics 1–9 and 11 before GS2 part 1", learn=False); ca_dec(17, 30); law(D(12, 17), 30)
# back from Delhi in the morning
gs(D(12, 14), "GS2 topics 1–4 (back from Delhi in the morning)", mins=300); ca_dec(14); law(D(12, 14), 30); wr(D(12, 14))
gs(D(12, 21), "GS3 topics 1–3 (back from Delhi in the morning)", mins=300); ca_dec(21); law(D(12, 21), 30); wr(D(12, 21))
# 19 Dec: GS2 revision till 5 pm, friend's function in the evening, no Law
gs(D(12, 19), "GS2 revision till 5 pm (friend's function in the evening, no Law today)", learn=False, mins=420); ca_dec(19, 30)
# Delhi days: travel that morning, back next morning
gs(D(12, 13), "Revise GS1 on the way", learn=False, mins=60); ca_dec(13, 30)
it(D(12, 13), "job", 30, "Download Professor SP's June–October PDFs (on the train)", by="2026-12-21")
gs(D(12, 20), "Revise GS2 on the way", learn=False, mins=60); ca_dec(20, 30)
gs(D(12, 27), "Revise GS3 on the way (friends night after the paper)", learn=False, mins=60); ca_dec(27, 30)
ca_dec(28); law(D(12, 28), 60)  # travel back: CA and Law only
gs(D(1, 1), "GS4 topic 8: six timed case studies", learn=False); it(D(1, 1), "ca", 60, "CA notes: anything left of May–August", learn=True); law(D(1, 1)); wr(D(1, 1))
gs(D(1, 2), "GS4 revision: thinkers and the keyword sheet", learn=False); it(D(1, 2), "ca", 60, "CA notes: anything left of May–August", learn=True); law(D(1, 2)); wr(D(1, 2))
gs(D(1, 3), "Read the GS4 keyword sheet on the way", learn=False, mins=60); it(D(1, 3), "ca", 30, "CA on the move", learn=False)
gs(D(1, 4), "GS4 revision, light (back from Delhi)", learn=False, mins=90)
# Sunday 6 Dec: the weekly review
it(D(12, 6), "review", 15, "Sunday review: 15 minutes here, then answer the review chat")

# ---- January: prelims mode. CA Plan A: hour 1 new notes, hours 2-3 a month's revision or 50 Professor SP questions ----
CA_JAN = {
    5: ("November notes", "revise June", 150), 6: ("November notes", "June questions 1–50", 180),
    7: ("November notes", "June questions 51–100", 180), 8: ("November notes", "June questions 101–150", 180),
    9: ("November notes", "revise July", 150), 10: ("November notes", "July questions 1–50", 180),
    11: ("November notes (finish)", "July questions 51–100", 180), 12: ("December notes", "July questions 101–150", 180),
    13: ("December notes", "revise August", 150), 14: ("December notes", "August questions 1–50", 180),
    15: ("December notes", "August questions 51–100", 180), 16: ("December notes", "August questions 101–150", 180),
    17: ("December notes", "revise September (brother's notes)", 150), 18: ("December notes (finish)", "September questions 1–50", 180),
    19: ("September questions 51–75", "September questions 76–125", 180), 20: ("September questions 126–150", "revise October (brother's notes)", 150),
    21: ("October questions 1–25", "October questions 26–75", 180), 22: ("October questions 76–100", "October questions 101–150", 180),
    23: ("November questions 1–25", "revise November", 150), 24: ("November questions 26–50", "November questions 51–100", 180),
    25: ("revise March 2026 (the spare hour)", "November questions 101–150", 180), 26: ("December questions 1–25", "revise December", 150),
    27: ("December questions 26–50", "December questions 51–100", 180), 28: ("revise April 2026 (the spare hour)", "December questions 101–150", 180),
    29: ("revise January 2026", "revise February 2026", 180),
}
for day, (a, b, m) in CA_JAN.items():
    it(D(1, day), "ca", m, "CA: %s, then %s" % (a, b), learn=a.startswith(("November notes", "December notes")))
CSAT = {
    5: "the 12 easy 2026 questions (15, 20, 29, 30, 48, 55, 56, 60, 61, 69, 70, 80)", 6: "basics of numbers",
    7: "unit place and divisibility", 8: "zeroes", 9: "HCF and LCM", 10: "remainder", 11: "remainder; the week's mistakes",
    12: "average", 13: "percentage", 14: "ratio and proportion", 15: "ratio and proportion; practice", 16: "equations",
    17: "time and work", 18: "time and work; practice", 19: "time, speed and distance", 20: "time, speed and distance; practice",
    21: "basic permutations", 22: "basic permutations; practice", 23: "one timed maths section, then review",
    24: "the mistakes page and the week's weakest topic", 25: "data sufficiency, direction", 26: "seating and ranking",
    27: "blood relations, if-then", 28: "syllogism", 29: "one timed reasoning section, then review",
}
for day, t in CSAT.items():
    it(D(1, day), "csat", 90, "CSAT: " + t + (" (try 4–5 past questions first; stuck → the UPSC Wallah video, then practise)" if day in (6, 12, 19, 25) else ""), learn=day not in (11, 23, 24, 29))
# 5 Jan: GS4 part 2 at 2:30
gs(D(1, 5), "Revise GS4 before GS4 part 2 (topics 3, 6, 7, 8)", learn=False, mins=120); law(D(1, 5), 30)
# 6-7 Jan: essays, two a day (90 min each)
it(D(1, 6), "essay", 120, "Essay research for Essays 2 and 3 (your ESSAY page in Notion)")
it(D(1, 7), "essay", 120, "Essay research for Essays 4 and 5 (your ESSAY page in Notion)")
# collation: theme list, ancient history, then art and culture
it(D(1, 8), "col", 120, "Collation: one theme list from the PYQs and the Civilsdaily micro themes (mark themes asked twice or more)", learn=True)
it(D(1, 8), "col", 60, "Collation: ancient history, per theme check your notes and add only what's missing", learn=True)
it(D(1, 9), "col", 180, "Collation: ancient history", learn=True)
for day in (11, 12, 13, 14):
    it(D(1, day), "col", 120, "Collation: ancient history" + (" (finish)" if day == 14 else ""), learn=True)
for day in (15, 16, 18, 19):
    it(D(1, day), "col", 120, "Collation: art and culture" + (" (finish)" if day == 19 else ""), learn=True)
for day in (8, 9, 11, 12, 13, 14, 15, 16, 18, 19):
    law(D(1, day))
for day in (8, 9):
    wr(D(1, day))
# subject cycle and mocks
for day in (20, 21, 22, 23):
    it(D(1, day), "cycle", 300, "Polity: your notes as they are, PYQs, POLITICAL PRELIMS IMP" + (" (finish)" if day == 23 else ""))
for day in (26, 27, 28):
    it(D(1, day), "cycle", 300, "Modern history: your notes, Spectrum personality pages (one line per person, tied to a movement), PYQs" + (" (finish)" if day == 28 else ""))
it(D(1, 24), "mock", 210, "Mock 1: polity sectional, review, type its pointers into PRELIMS POINTERS", fixed=True, cal=True)
it(D(1, 25), "mock", 210, "Mock 2: a full-length paper, review, type its pointers", fixed=True, cal=True)
it(D(1, 25), "mock", 90, "Fix what Mock 2 showed")
it(D(1, 29), "mock", 210, "Mock 3: modern history sectional, review, type its pointers", fixed=True, cal=True)
it(D(1, 29), "mock", 30, "Fix what Mock 3 showed")
# review, rest
it(D(1, 10), "review", 60, "Review of the whole run with Claude, then plan the rest of January", fixed=True, cal=True)
it(D(1, 30), "rest", 0, "Full break day, no study", fixed=True, cal=True)
it(D(1, 31), "rest", 0, "Full break day, no study", fixed=True, cal=True)

# ---- one-time jobs: on a day, with a deadline. Missed ones go back to the list ----
JOBS = [
    (D(12, 4), 45, "Book Delhi travel and stays (13, 20, 27 Dec, 3 Jan)", "2026-12-06"),
    (D(12, 5), 15, "Confirm the GS3 Delhi date (26 or 27 Dec); move it on the Tests tab if it's the 26th", "2026-12-06"),
    (D(12, 5), 10, "Ask Mum for the first 7 Torts topics", "2026-12-06"),
    (D(12, 9), 15, "Decide: renew the other Claude account for a month to run the Law topics (the Law schedule needs about 5 topics a week)", "2026-12-09"),
    (D(12, 10), 15, "Check whether GS4 part 2 on 5 Jan is still evaluated", "2026-12-10"),
    (D(12, 31), 60, "Signature scan, OTR profile, centre choice", "2026-12-31"),
    (D(1, 4), 30, "Print CSAT past papers 2011–2025 and OMR sheets", "2027-01-04"),
    (D(1, 4), 15, "Decide on the essay test series (now or after prelims)", "2027-01-04"),
    (D(1, 4), 30, "Application photo with name and date printed (no more than 10 days old on 13 Jan)", "2027-01-12"),
    (D(1, 8), 15, "Send Essays 2–5 to Professor SP; confirm how many he'll check", "2027-01-08"),
    (D(1, 11), 15, "CA check-in: Plan A or B (pace, and the December magazine)", "2027-01-11"),
    (D(1, 13), 90, "Prelims form: ID details, photo and signature, fee; save the submitted form as PDF (13–15 Jan)", "2027-01-15"),
    (D(1, 15), 20, "Buy the ForumIAS prelims test series", "2027-01-15"),
    (D(1, 15), 10, "Check on brother's Sep–Oct notes (late? swap Sep–Oct with Nov–Dec)", "2027-01-15"),
    (D(1, 19), 15, "Blank maps or atlas ready", "2027-01-19"),
    (D(1, 29), 60, "Make the run page for Feb–May", "2027-01-29"),
]
for d, m, t, by in JOBS:
    it(d, "job", m, t, by=by, cal=t.startswith("Prelims form"))
it(D(1, 9), "pyq", 30, "PRELIMS POINTERS: review the environment test page (30 min)", by="2027-01-10")
it(D(1, 12), "pyq", 90, "PRELIMS POINTERS: review the cut list, part 1", by="2027-01-15")
it(D(1, 14), "pyq", 90, "PRELIMS POINTERS: review the cut list, part 2", by="2027-01-15")

# ---- Law Optional, Short Plus route (finalised 2 Dec): 29 topics, one a day on its day. Start the Duet run in the
#      morning (about 1.5 h in the background), check its report and approve the Notion write in the Law hour.
#      About 5 topics a week: more than one account's weekly usage can carry next to the coaches and chats. ----
LAW_SCHED = (
    [(D(12, d), "Contracts topic %d" % n) for d, n in zip([4, 5, 7, 9, 10, 12, 14], range(7, 14))] +
    [(D(12, d), "Torts topic %d" % n) for d, n in zip([15, 16, 18, 22, 23, 24, 25], range(1, 8))] +
    [(D(12, d) if d > 3 else D(1, d), "Torts topic %d" % n) for d, n in zip([26, 28, 29, 30, 31, 1, 2], range(8, 15))] +
    [(D(1, d), "Contemporary topic %d" % n) for d, n in zip([8, 9, 11, 12, 13, 14, 15, 16], range(1, 9))])
for d, topic in LAW_SCHED:
    extra = (" (note the weekly usage meter before and after: this run sets the pace)" if topic == "Contracts topic 7" else
             " (needs Mum's material)" if not topic.startswith("Contracts") else "")
    it(d, "law", 60, "Law · %s: start the Duet run in the morning; check it and approve the Notion write in the Law hour%s" % (topic, extra), by="2027-01-19")
it(D(12, 5), "law", 10, "Law: read topic 7's cost on the weekly meter; over 20% of a week per topic means the Law items need re-spacing (tell the coach)")
it(D(12, 16), "job", 10, "Ask Mum for Torts topics 8–14 (needed from 26 Dec)", by="2026-12-20")
it(D(12, 23), "job", 10, "Ask Mum for the 8 Contemporary topics (needed from 8 Jan)", by="2026-12-31")
it(D(1, 18), "law", 120, "Law: check the old fixes for the 8 International Law briefs against live Notion", by="2027-01-19")

# ---- the list: work with no fixed day yet; the Sunday fill puts it on days with room ----
LIST = [
    ("mgp", 60, "MGP copy: GS3 part 2 (when it's back): read it, then the Test analysis row", "", True),
    ("mgp", 60, "MGP copy: GS2 part 2 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: GS4 part 1 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: GS2 part 1 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: Delhi full-length GS1 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: Delhi full-length GS2 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: Delhi full-length GS3 (when it's back)", "", True),
    ("mgp", 60, "MGP copy: Delhi full-length GS4 (when it's back)", "", True),
    ("ca", 90, "Revise May 2026 CA notes (moved off the 31 Jan break day)", "2027-02-05"),
    ("job", 30, "Try merging Professor SP's daily PDFs (January)", "2027-01-31"),
]
for row in LIST:
    ws, m, t, by = row[:4]
    it("", ws, m, t, **({"by": by} if by else {}), **({"wait": True} if len(row) > 4 else {}))

# ---- ids, flex minutes, checks ----
def day_kind(d):
    return KIND.get(d, "normal")
seen = {}
for x in ITEMS:
    key = (x["d"].replace("-", "")[2:] if x["d"] else "list") + "-" + x["ws"]
    seen[key] = seen.get(key, 0) + 1
    x["id"] = key + ("" if seen[key] == 1 else str(seen[key]))
days = sorted({x["d"] for x in ITEMS if x["d"]})
for d in days:
    rows = [x for x in ITEMS if x["d"] == d]
    fixed = sum(x["min"] for x in rows if x["min"] != "flex")
    for x in rows:
        if x["min"] == "flex":
            x["min"] = max(60, BUDGET[day_kind(d)] - fixed)
problems = []
for d in days:
    load = sum(x["min"] for x in ITEMS if x["d"] == d)
    b = BUDGET[day_kind(d)]
    if load > b: problems.append("%s %s: %d min planned, budget %d" % (d, day_kind(d), load, b))
if "-v" in sys.argv:
    for d in days:
        load = sum(x["min"] for x in ITEMS if x["d"] == d)
        print(d, day_kind(d).ljust(7), "%4d/%4d" % (load, BUDGET[day_kind(d)]), " | ".join("%s %d" % (x["ws"], x["min"]) for x in ITEMS if x["d"] == d))
for p in problems: print("OVER:", p)
out = []
for x in ITEMS:
    o = {k: v for k, v in x.items() if v not in (None, False) and k != "id"}
    o["id"] = x["id"]
    out.append(o)
js = ("/* ---------- the plan to 31 Jan (built by tools/make_run.py from the 2 Dec handoff) ----------\n"
      "   Each row is one piece of work on a day, or in the list (d:\"\"). The page keeps them in plan/run, where the\n"
      "   page, the coaches and any chat can tick, move, add or drop them. min = planned minutes; by = deadline;\n"
      "   learn = new learning (moves to the list on a revision-only day); fixed/cal = a fixed point with a calendar event. */\n"
      "const RUN_V=1;\nconst RUN0=" + json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("},{", "},\n{") + ";\n"
      "const RUN_BUDGET=" + json.dumps(BUDGET, separators=(",", ":")) + ";\n")
pathlib.Path(__file__).resolve().parent.parent.joinpath("src/05b-the-run-plan.part").write_text(js, encoding="utf-8")
print(len(out), "items,", len(js), "bytes;", len(problems), "days over budget")
