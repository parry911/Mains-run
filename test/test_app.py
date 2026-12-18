"""The checklist and the cases that broke before, run in a phone-sized browser against a copy of Perry's data.

    pytest -q test/                      # the new page (dist/index.html, built by tools/build.py)
    BUILD=legacy/index.html pytest -q    # the old page, to see which of these it fails
"""
import copy, json, re, sys, pathlib
import pytest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from harness import App, load_seed

SEED = load_seed()
TOMORROW = "2026-12-02"   # GS2 part 2's paper day (ST2) in the 2 Dec calendar; the copied data has it unwritten


def ai_day(d="2026-12-02", paper=True):
    """a Plan-my-day timetable like the ones Perry makes, for a day with no saved plan yet"""
    segs = [
        {"id": "g", "t": 300, "e": 330, "label": "Gurbani", "type": "break", "note": ""},
        {"id": "s1", "t": 330, "e": 480, "label": "Study block", "type": "study", "note": ""},
        {"id": "b1", "t": 480, "e": 495, "label": "Short break, no phone", "type": "break", "note": ""},
        {"id": "s0", "t": 495, "e": 600, "label": "Study block", "type": "study", "note": ""},
        {"id": "n1", "t": 600, "e": 660, "label": "Breakfast and newspaper", "type": "news", "note": ""},
        {"id": "s2", "t": 660, "e": 810, "label": "Study block", "type": "study", "note": ""},
        {"id": "l1", "t": 810, "e": 870, "label": "Lunch, shower, rest", "type": "break", "note": ""},
    ]
    if paper:
        segs.append({"id": "p1", "t": 870, "e": 1050, "label": "GS2 part 2 paper", "type": "paper", "note": ""})
    else:
        segs.append({"id": "s4", "t": 870, "e": 1050, "label": "Study block", "type": "study", "note": ""})
    segs += [
        {"id": "b2", "t": 1050, "e": 1140, "label": "Break, phone time", "type": "break", "note": ""},
        {"id": "din", "t": 1140, "e": 1200, "label": "Dinner", "type": "break", "note": ""},
        {"id": "s3", "t": 1200, "e": 1290, "label": "Study block", "type": "study", "note": ""},
    ]
    return {"segs": segs, "lights": 1320, "summary": "Revise, write ST4 at 2:30, light evening.", "at": 1,
            "answers": {"about": [], "push": "normal", "fixed": "", "more": ""}, "prev": None}


def with_day(d, log):
    def edit(seed):
        seed["logs/" + d] = log
    return edit


def tomorrow_app(**kw):
    return App(now=TOMORROW + " " + kw.pop("at", "10:00"),
               edit=with_day(TOMORROW, {"ai": ai_day(), "start": 300, "startHow": "ai", "startAt": 1, "savedAt": 1}), **kw)


def row(app, name):
    return app.page.locator("#day ul.tt li", has=app.page.locator("b", has_text=re.compile("^" + re.escape(name) + "$")))


def brk(app, label):
    return app.page.locator("#day ul.tt li.br", has_text=label)


# ---------- loading ----------

def test_loading_writes_nothing():
    with App() as app:
        app.settle(800)
        w = app.writes()
        assert [x["path"] for x in w] == ["plan/run"]      # the first open seeds the plan to 31 Jan, once
        seeded = w[0]["data"]
        assert seeded["v"] >= 1 and len(seeded["items"]) > 200
    def edit(seed):
        seed["plan/run"] = seeded
    with App(edit=edit) as app:
        app.settle(800)
        assert app.writes() == []
        assert app.errors == []


def test_every_day_and_tab_renders():
    with App() as app:
        prev = app.page.get_by_role("button", name="Previous day")
        while prev.is_enabled():
            prev.click()
        assert "Mon 9 Nov" in app.text("#day h2")
        nxt = app.page.get_by_role("button", name="Next day")
        seen = 1
        while nxt.is_enabled():
            nxt.click(); seen += 1
        assert "Sun 31 Jan" in app.text("#day h2")
        assert seen == 84
        for v in ["log", "tests", "calendar", "law", "mind", "jobs", "today"]:
            app.page.click(f"nav.tabs button[data-v={v}]"); app.settle(150)
        assert app.errors == []
        w = app.writes()
        # only the one-time seed of the plan, the calendar catching up with the renamed tests, and the coaches' mirror
        assert {x["path"] for x in w} <= {"plan/run", "plan/state", "plan/schedule"}
        assert all(set(x["data"]) <= {"gcal"} for x in w if x["path"] == "plan/state"), [x["data"].keys() for x in w if x["path"] == "plan/state"]


def test_read_only_view():
    with App(owner=False) as app:
        assert "Read-only" in app.text("#sync")
        assert app.page.locator("#aiChange").count() == 0
        assert app.page.locator("#day li[role=button]").count() == 0
        app.page.locator("#day ul.tt li").nth(2).click()
        assert app.page.locator("#sheetOv").is_hidden()
        assert app.writes() == []


def same_timetables(app_a, app_b):
    """walk every day in both pages and compare what Copy timetable produces"""
    out = []
    for app in (app_a, app_b):
        texts = {}
        prev = app.page.get_by_role("button", name="Previous day")
        while prev.is_enabled():
            prev.click()
        nxt = app.page.get_by_role("button", name="Next day")
        while True:
            d = app.text("#day h2")
            btn = app.page.get_by_role("button", name="Copy timetable")
            if btn.count():
                btn.click(); app.settle(60)
                texts[d] = app.page.evaluate("navigator.clipboard.readText()")
            else:
                texts[d] = None
            if not nxt.is_enabled():
                break
            nxt.click()
        out.append(texts)
    return out


def test_same_timetables_as_the_old_page_for_every_day():
    """Your days come out exactly as before: rule-built, Build-my-day and Plan-my-day days alike."""
    with App(html="legacy/index.html", owner=False) as old, App(html="dist/index.html", owner=False) as new:
        a, b = same_timetables(old, new)
    assert len(a) == 56
    # the 2 Dec replan changed the calendar from 26 Nov on; the days before it must come out exactly as before
    keep = list(a)[:17]
    assert keep[-1] == "Wed 25 Nov"
    diff = [d for d in keep if a[d] != b[d]]
    assert diff == [], diff[:3]
    assert sum(1 for d in keep if a[d]) >= 12   # travel, wedding, Delhi and light-Sunday days have no timetable


# ---------- Today: logging ----------

def test_minutes_button_logs_a_block():
    with tomorrow_app() as app:
        r = row(app, "Study block 1")
        r.get_by_role("button", name="Minutes studied in Study block 1").click()
        r.locator("input.mininp").fill("120")
        r.get_by_role("button", name="Save").click(); app.settle()
        b = app.store("logs/" + TOMORROW)["blocks"]["s1"]
        assert b["hours"] == 2 and b["name"] == "Study block 1" and b["t"] == 330
        assert "2h of 2h 30m" in row(app, "Study block 1").inner_text()


def test_tick_and_untick():
    with tomorrow_app() as app:
        row(app, "Study block 3").get_by_role("checkbox").check(); app.settle()
        assert app.store("logs/" + TOMORROW)["blocks"]["s2"]["hours"] == 2.5
        row(app, "Study block 3").get_by_role("checkbox").uncheck(); app.settle()
        assert "s2" not in (app.store("logs/" + TOMORROW).get("blocks") or {})


def test_tap_a_block_to_log_topics():
    with tomorrow_app() as app:
        row(app, "Study block 2").locator(".nm").click()
        assert app.page.locator("#sheetBody h3").inner_text() == "What did you do?"
        first = app.page.locator("#sheetBody ul.todo li input[type=checkbox]").first
        label = app.page.locator("#sheetBody ul.todo li label").first.inner_text()
        first.check()
        app.page.locator("#sheetBody button.primary", has_text="Save").click(); app.settle()
        b = app.store("logs/" + TOMORROW)["blocks"]["s0"]
        assert b["hours"] == 1.75
        assert b["topics"] or b["items"], label
        assert "✓" in row(app, "Study block 2").inner_text()


def test_paper_tick_marks_the_test_written():
    with tomorrow_app(at="17:40") as app:
        row(app, "GS2 part 2 paper").get_by_role("checkbox").click()
        assert "Did you write" in app.page.locator("#sheetBody h3").inner_text()
        app.page.locator("#sheetBody button.primary", has_text="Written").click(); app.settle()
        t = app.store("plan/state")["tests"]["ST2"]
        assert t["done"] is True and t["writtenOn"] == TOMORROW
        assert app.store("logs/" + TOMORROW)["blocks"]["p1"]["items"] == ["w-ST2"]


def test_reward_when_the_day_crosses_10_hours():
    with App(now="2026-11-25 22:40") as app:   # 7h 10m done
        app.page.get_by_role("button", name="+ Log other study").click()
        app.page.locator("#sheetBody #lgHrs, #sheetBody input").first.wait_for()
        box = app.page.locator("#sheetBody")
        hrs = box.locator("input[type=number]")
        hrs.first.fill("3")
        if hrs.count() > 1:
            hrs.nth(1).fill("0")
        box.locator("button.primary", has_text="Save").click()
        app.page.wait_for_selector("#sheetOv:not([hidden]) #sheetBody.reward", timeout=5000)   # the reward sheet
        app.page.wait_for_function("Object.keys(window.__T.store.get('logs/2026-11-25').blocks).length===6", timeout=5000)
        assert app.errors == []


# ---------- Today: changing the plan ----------

def test_change_a_break_on_a_plan_my_day_day_and_undo():
    with tomorrow_app() as app:
        brk(app, "Dinner").click()
        assert app.page.locator("#sheetBody h3").inner_text() == "Change this slot"
        app.page.fill("#slFrom", "19:30"); app.page.fill("#slTo", "20:30")
        app.page.locator("#sheetBody button.primary", has_text="Save").click(); app.settle()
        ai = app.store("logs/" + TOMORROW)["ai"]
        din = [s for s in ai["segs"] if s["id"] == "din"][0]
        assert (din["t"], din["e"]) == (1170, 1230)
        s3 = [s for s in ai["segs"] if s["id"] == "s3"][0]
        assert s3["t"] == 1230                          # the study block after it was trimmed around it
        assert ai["prev"]["segs"][-2]["t"] == 1140
        assert "7:30" in brk(app, "Dinner").inner_text()
        app.page.get_by_role("button", name="Undo last change").click(); app.settle()
        din = [s for s in app.store("logs/" + TOMORROW)["ai"]["segs"] if s["id"] == "din"][0]
        assert din["t"] == 1140


def test_turn_a_break_into_study():
    with tomorrow_app() as app:
        brk(app, "Break, phone time").click()
        app.page.check("#slStudy")
        app.page.locator("#sheetBody button.primary", has_text="Save").click(); app.settle()
        seg = [s for s in app.store("logs/" + TOMORROW)["ai"]["segs"] if s["id"] == "b2"][0]
        assert seg["type"] == "study" and seg["label"] == "Study block"
        assert row(app, "Study block 5").count() == 1


def test_change_a_block_time_from_the_log_sheet():
    with tomorrow_app() as app:
        row(app, "Study block 1").locator(".nm").click()
        app.page.get_by_role("button", name="Change this block's time or name").click()
        app.page.fill("#slFrom", "06:00"); app.page.fill("#slTo", "08:00")
        app.page.locator("#sheetBody button.primary", has_text="Save").click(); app.settle()
        s1 = [s for s in app.store("logs/" + TOMORROW)["ai"]["segs"] if s["id"] == "s1"][0]
        assert (s1["t"], s1["e"]) == (360, 480) and s1["label"] == "Study block"


def test_lights_out_after_midnight():
    with tomorrow_app() as app:
        app.page.locator("#day ul.tt li", has_text="Lights out").click()
        app.page.fill("#slFrom", "00:30")
        app.page.locator("#sheetBody button.primary", has_text="Save").click(); app.settle()
        lg = app.store("logs/" + TOMORROW)
        assert lg["ai"]["lights"] == 1470 and lg.get("lightsAt") is None
        assert "12:30" in app.page.locator("#day ul.tt li", has_text="Lights out").inner_text()


def test_change_box_logs_what_you_did():
    reply = {"lights": "22:00", "summary": "Logged the morning.", "slots": [
        {"id": "g", "start": "05:00", "end": "05:30", "label": "Gurbani", "type": "break"},
        {"id": "s1", "start": "05:30", "end": "08:00", "label": "Study block", "type": "study", "done": True, "studied_min": 120},
        {"id": "b1", "start": "08:00", "end": "08:15", "label": "Short break, no phone", "type": "break"},
        {"id": "s0", "start": "08:15", "end": "10:00", "label": "Study block", "type": "study", "done": True},
        {"id": "n1", "start": "10:00", "end": "11:00", "label": "Breakfast and newspaper", "type": "news"},
        {"id": "s2", "start": "11:00", "end": "13:30", "label": "Study block", "type": "study"},
        {"id": "l1", "start": "13:30", "end": "14:30", "label": "Lunch, shower, rest", "type": "break"},
        {"id": "p1", "start": "14:30", "end": "17:30", "label": "GS2 part 2 paper", "type": "paper"},
        {"id": "din", "start": "19:00", "end": "20:00", "label": "Dinner", "type": "break"},
        {"id": "s3", "start": "20:00", "end": "21:30", "label": "Study block", "type": "study"}]}
    with tomorrow_app(replies=[reply]) as app:
        app.page.fill("#aiChange", "studied 5:30 to 7:30 and 8:15 to 10")
        app.page.get_by_role("button", name="Change", exact=True).click(); app.settle(800)
        lg = app.store("logs/" + TOMORROW)
        assert lg["blocks"]["s1"]["hours"] == 2 and lg["blocks"]["s0"]["hours"] == 1.75
        assert lg["ai"]["lights"] == 1320 and lg["ai"]["prev"]
        assert "done" not in json.dumps(lg["ai"]["segs"])
        assert "studied 5:30" in app.prompts()[0]


def test_plan_my_day():
    reply = {"lights": "22:30", "summary": "A normal day.", "slots": [
        {"start": "11:30", "end": "12:00", "label": "Gurbani", "type": "break"},
        {"start": "12:00", "end": "14:00", "label": "Study block", "type": "study"},
        {"start": "14:00", "end": "15:00", "label": "Lunch", "type": "break"},
        {"start": "15:00", "end": "17:30", "label": "Study block", "type": "study"}]}
    with App(now="2026-11-28 11:20", replies=[reply]) as app:
        app.page.fill("#aiWake", "11:30")
        app.page.get_by_role("button", name="Plan my day").click(); app.settle(800)
        lg = app.store("logs/2026-11-28")
        assert lg["start"] == 690 and lg["ai"]["lights"] == 1350
        assert "Starts at 11:30" in app.prompts()[0]
        assert row(app, "Study block 2").count() == 1
        assert "Early" in app.text("#nowline") and "11:30" in app.text("#nowline")


# ---------- tests moving under a saved timetable ----------

def move_test(app, name, to):
    app.page.click("nav.tabs button[data-v=tests]"); app.settle(200)
    ok = app.page.evaluate("""name=>{for(const b of document.querySelectorAll('button')){if(b.textContent!=='Move or skip'||!b.offsetParent)continue;
        let c=b.parentElement;while(c&&c.querySelectorAll('button').length<2&&!c.textContent.includes(name))c=c.parentElement;
        while(c&&!c.textContent.includes(name)&&c.parentElement)c=c.parentElement;
        if(c&&c.textContent.includes(name)&&[...c.querySelectorAll('button')].filter(x=>x.textContent==='Move or skip').length===1){b.click();return true}}return false}""", name)
    assert ok, name
    app.page.fill("#mvDate", to)
    app.page.dispatch_event("#mvDate", "input")
    app.page.click("#mvGo"); app.settle(500)
    app.page.click("nav.tabs button[data-v=today]"); app.settle()


def test_moving_a_test_on_its_own_day_turns_the_paper_into_study():
    with tomorrow_app(at="10:00") as app:
        assert row(app, "GS2 part 2 paper").count() == 1
        move_test(app, "GS2 part 2 · topics 10, 12–20", "2026-12-04")
        assert app.store("plan/state")["tests"]["ST2"]["date"] == "2026-12-04"
        assert row(app, "GS2 part 2 paper").count() == 0
        assert "paper slot is now study time (GS2 part 2 moved to 4 Dec)" in app.text("#day")
        assert "GS2 part 2 paper" not in app.page.locator("#day ul.tt").inner_text()
        app.page.wait_for_function("window.__T.mcp.some(c=>c.tool==='update_event'&&c.args.eventId==='a6u43q81krjog6jjf03vfeiruc'&&c.args.summary==='GS2 part 2 · topics 10, 12–20')", timeout=8000)


def test_a_test_moved_onto_a_planned_day_asks_to_plan_again():
    def edit(seed):
        seed["logs/2026-12-04"] = {"ai": ai_day("2026-12-04", paper=False), "start": 300, "startHow": "ai", "startAt": 1}
    with App(now="2026-12-04 09:00", edit=edit) as app:   # after the 2 Dec replan: moves made before it don't count
        move_test(app, "GS2 part 2 · topics 10, 12–20", "2026-12-04")
        assert "GS2 part 2 is on this day now, but this timetable has no paper slot." in app.text("#day")
        app.page.locator("#day .banner").get_by_role("button", name="Plan again").click()
        assert app.page.get_by_role("button", name="Plan my day").count() == 1


# ---------- saving: other writers are never overwritten ----------

def test_a_stale_day_copy_does_not_wipe_other_changes():
    with tomorrow_app() as app:
        # the nightly coach (or the SOS chat) changes today's record, and this phone never hears about it
        cur = app.store("logs/" + TOMORROW)
        cur["blocks"] = {"zz": {"name": "Talk & log", "hours": 1, "what": "Polity", "t": None, "e": None}}
        cur["coach"] = "keep me"
        app.ext_silent("logs/" + TOMORROW, cur)
        row(app, "Study block 1").get_by_role("checkbox").check(); app.settle()
        lg = app.store("logs/" + TOMORROW)
        assert lg["coach"] == "keep me"
        assert set(lg["blocks"]) == {"zz", "s1"}


def test_a_stale_plan_copy_does_not_undo_a_test_move():
    with tomorrow_app() as app:
        plan = app.store("plan/state")
        plan["tests"]["ST5"]["date"] = "2026-12-02"           # the Sunday review moved ST5
        plan["tests"]["ST5"]["moves"] = (plan["tests"]["ST5"].get("moves") or []) + [{"from": "2026-12-01", "to": "2026-12-02", "reason": "review", "at": 2}]
        app.ext_silent("plan/state", plan)
        app.page.locator("#day ul.todo li input[type=checkbox]").first.check(); app.settle()
        after = app.store("plan/state")
        assert after["tests"]["ST5"]["date"] == "2026-12-02"
        assert after["topics"] != plan["topics"] or after["tests"] != plan["tests"]


def test_writes_only_the_fields_that_changed():
    with tomorrow_app() as app:
        row(app, "Study block 1").get_by_role("checkbox").check(); app.settle()
        w = [x for x in app.writes() if x["path"] == "logs/" + TOMORROW]
        assert w and all(x["kind"] == "update" for x in w)
        assert set(w[-1]["data"]) <= {"blocks", "realH", "savedAt"}


# ---------- SOS and the coach link ----------

def test_minimum_day():
    with App(now="2026-11-28 15:02") as app:
        app.page.click("#sosBtn"); app.settle()
        app.page.locator("#sosBody button.sos-choice", has_text="Minimum day").click(); app.settle(800)
        lg = app.store("logs/2026-11-28")
        assert [s["id"] for s in lg["ai"]["segs"]][:2] == ["md-g", "md-1"]
        app.page.click("#sosClose")
        if app.page.locator("#sosClose").is_visible():
            app.page.click("#sosClose")
        app.settle()
        assert "Minimum day: Gurbani, two study blocks" in app.text("#day")


def test_coach_link_from_the_sos_app_opens_the_craving_coach():
    with App(hash="#craving-burger-nh-h20-b3-r500-w2") as app:
        app.settle(600)
        body = app.text("#sosBody")
        assert "burger" in body
        assert app.errors == []


def test_overdue_test_alert():
    pytest.skip("hidden on 11 Dec 2026 (HIDE in 02-script-start.part); take the key out to test it again")
    with App(now="2026-11-30 10:00") as app:
        a = app.text("#alerts")
        assert "GS3 part 2 · topics 11–20 was due Sun 29 Nov" in a and "I wrote it" in a


# ---------- other tabs ----------

def test_log_tab_top3_and_note_save_as_you_type():
    with App(now="2026-11-25 22:40") as app:
        app.page.click("nav.tabs button[data-v=log]"); app.settle(200)
        app.page.fill("#lgTop0", "Finish ST4 topics 17-20")
        app.page.fill("#lgNote", "Good evening block")
        app.settle(2000)
        lg = app.store("logs/2026-11-25")
        assert lg["top3"][0] == "Finish ST4 topics 17-20" and lg["note"] == "Good evening block"
        assert lg["ai"]["segs"]                     # the timetable is untouched
        w = [x for x in app.writes() if x["path"] == "logs/2026-11-25"]
        assert w and set(w[-1]["data"]) <= {"top3", "note", "savedAt"}


def test_weeks_tap_a_day_opens_it():
    pytest.skip("hidden on 11 Dec 2026 (HIDE in 02-script-start.part); take the key out to test it again")
    with App(now="2026-11-25 22:40") as app:
        app.page.click("nav.tabs button[data-v=calendar]"); app.settle(200)
        app.page.locator("[aria-label^='Fri 20 Nov']").first.click(); app.settle(300)
        assert "Fri 20 Nov" in app.text("#day h2")
        assert app.page.locator("#day ul.tt li").count() > 5   # the Build-my-day timetable he made that day


def test_past_rule_day_logs_through_the_same_screen():
    with App(now="2026-11-25 22:40") as app:
        app.page.click("nav.tabs button[data-v=calendar]"); app.settle(200)
        app.page.locator("[aria-label^='Thu 12 Nov']").first.click(); app.settle(300)
        before = app.store("logs/2026-11-12")
        box = row(app, "Study").get_by_role("checkbox")
        box.uncheck(); app.settle()
        mid = app.store("logs/2026-11-12")
        assert len(mid["blocks"]) == len(before["blocks"]) - 1
        box.check(); app.settle()
        after = app.store("logs/2026-11-12")
        assert len(after["blocks"]) == len(before["blocks"])
        assert after["slots"] == before["slots"] and after["asleep"] == before["asleep"]
        assert "Planned 10h" in app.text("#day")


# ---------- the trial copy ----------

def test_trial_copies_the_backup_into_its_own_database_once():
    root = pathlib.Path(__file__).parent.parent
    seed = (root / "dist/trial/seed.json").read_text()
    with App(html="dist/trial/index.html", seed={}, files={"seed.json": seed}) as app:
        app.page.wait_for_function("window.__T.store.has('plan/state')", timeout=8000); app.settle(800)
        assert "Trial copy" in app.text(".trialbar")
        n = len(json.loads(seed))
        assert len(app.page.evaluate("[...window.__T.store.keys()]")) == n
        assert app.store("logs/2026-11-25")["blocks"]["r1630"]["hours"] == 2.5
        assert "Planned 8h 30m" in app.text("#day")
        assert app.writes()[-1]["path"] == "plan/state"          # written last, so a cut-off copy reruns
        assert len([w for w in app.writes() if w["path"] == "plan/state"]) == 1


# ---------- the chats know the day, and change it only when asked ----------

def open_talk(app):
    app.page.click("#sosBtn"); app.settle()
    app.page.locator("#sosBody button.sos-choice", has_text="Talk & log").click(); app.settle(200)


def say(app, text, reply):
    app.page.evaluate("r=>window.__T.chatReplies.push(r)", reply)
    app.page.fill("#sosText", text); app.page.click("#sosSend"); app.settle(900)


def test_talk_and_log_plans_with_the_real_day_and_changes_only_when_asked():
    new_plan = {"lights": "00:00", "summary": "Gym at 11, ST4 at 6:30 pm.", "slots": [
        {"id": "g", "start": "05:00", "end": "05:30", "label": "Gurbani", "type": "break"},
        {"id": "s1", "start": "05:30", "end": "08:00", "label": "Study block", "type": "study"},
        {"start": "11:00", "end": "12:30", "label": "Gym", "type": "break"},
        {"id": "s2", "start": "12:30", "end": "15:00", "label": "Study block", "type": "study"},
        {"id": "p1", "start": "18:30", "end": "21:30", "label": "GS2 part 2 paper", "type": "paper"},
        {"id": "din", "start": "21:30", "end": "22:15", "label": "Dinner", "type": "break"}]}
    with tomorrow_app(at="08:20", replies=[new_plan]) as app:
        open_talk(app)
        say(app, "Should I go to gym today and keep the test in the evening? Don't change anything right now",
            {"text": "Your paper sits at 2:30 today. Here's a plan: gym 11–12:30, paper 6:30–9:30 pm. Want me to apply it?"})
        chat = app.page.evaluate("window.__T.chats[0]")
        ctx = chat["msgs"][0]["content"]
        assert "TODAY'S TIMETABLE" in ctx and "GS2 part 2 paper" in ctx and "14:30" in ctx.replace("2:30 pm", "14:30") or "2:30" in ctx
        assert "HIS DAY RULES" in ctx
        assert "change_today" in chat["tools"]
        before = app.store("logs/" + TOMORROW)["ai"]
        say(app, "Yes, do it", {"text": "Done.", "tools": [{"name": "change_today", "input": {"request": "gym 11 to 12:30, ST4 paper 6:30 to 9:30 pm"}}]})
        res = app.page.evaluate("window.__T.toolResults")
        assert res[-1]["name"] == "change_today" and res[-1]["result"]["done"] is True, res
        after = app.store("logs/" + TOMORROW)["ai"]
        assert any(s["type"] == "paper" and s["t"] == 1110 for s in after["segs"])
        assert after["prev"]["segs"] == before["segs"]          # Undo last change brings the old plan back
        assert "gym 11 to 12:30" in app.prompts()[-1]
        assert app.errors == []


# ---- 30 Nov 2026: the Change box re-plans the whole day, can move a test, and the page mirrors its schedule ----
def _day(slots, lights="22:00", summary="ok", **extra):
    d = {"lights": lights, "summary": summary, "slots": slots}; d.update(extra); return d


GAPPY = _day([
    {"id": "g", "start": "05:00", "end": "05:30", "label": "Gurbani", "type": "break"},
    {"id": "s1", "start": "05:30", "end": "08:00", "label": "Study block", "type": "study"},
    {"id": "b1", "start": "08:00", "end": "08:15", "label": "Short break, no phone", "type": "break"},
    {"id": "s0", "start": "08:15", "end": "10:00", "label": "Study block", "type": "study"},
    {"id": "s2", "start": "11:00", "end": "13:30", "label": "Study block", "type": "study"},
    {"id": "n1", "start": "19:00", "end": "20:00", "label": "Breakfast and newspaper", "type": "news"},
    {"id": "s3", "start": "20:00", "end": "22:00", "label": "Study block", "type": "study"}], summary="first try")
FIXED = _day([
    {"id": "g", "start": "05:00", "end": "05:30", "label": "Gurbani", "type": "break"},
    {"id": "s1", "start": "05:30", "end": "08:00", "label": "Study block", "type": "study"},
    {"id": "b1", "start": "08:00", "end": "08:15", "label": "Short break, no phone", "type": "break"},
    {"id": "s0", "start": "08:15", "end": "10:30", "label": "Study block", "type": "study"},
    {"id": "l1", "start": "10:30", "end": "11:00", "label": "Breakfast", "type": "break"},
    {"id": "s2", "start": "11:00", "end": "13:30", "label": "Study block", "type": "study"},
    {"id": "l2", "start": "13:30", "end": "14:30", "label": "Lunch, shower, rest", "type": "break"},
    {"id": "p1", "start": "14:30", "end": "17:30", "label": "GS2 part 2 paper", "type": "paper"},
    {"id": "b2", "start": "17:30", "end": "19:00", "label": "Break, phone time", "type": "break"},
    {"id": "n1", "start": "19:00", "end": "20:00", "label": "Newspaper", "type": "news"},
    {"id": "s3", "start": "20:00", "end": "22:00", "label": "Study block", "type": "study"}], summary="Newspaper to 7 pm; morning block runs to 10:30.")


def test_change_box_replans_the_whole_day_and_fixes_its_own_holes():
    with tomorrow_app(replies=[GAPPY, FIXED]) as app:
        app.page.fill("#aiChange", "move the newspaper to 7 pm and fix the day around it")
        app.page.get_by_role("button", name="Change", exact=True).click(); app.settle(1200)
        lg = app.store("logs/" + TOMORROW)
        p = app.prompts()
        assert len(p) == 2 and "PROBLEMS" in p[1] and "gap" in p[1]
        assert "re-fit everything around it" in p[0] and "shift every later slot" in p[0]
        segs = lg["ai"]["segs"]
        assert all(b["t"] <= a["e"] + 5 for a, b in zip(segs, segs[1:]))
        assert lg["ai"]["summary"].startswith("Newspaper to 7 pm")


def test_change_box_moves_any_test_delhi_ones_too():
    reply = dict(FIXED, test_moves=[{"test": "ST5", "date": "2026-12-04", "reason": "need one more day"},
                                    {"test": "GS3 full-length", "date": "2026-12-26", "reason": "centre date is the 26th"}], note="moved ST5 from the Change box")
    with tomorrow_app(replies=[reply]) as app:
        app.page.fill("#aiChange", "move GS4 part 1 to 4 Dec and Delhi GS3 to the 26th")
        app.page.get_by_role("button", name="Change", exact=True).click(); app.settle(1500)
        st = app.store("plan/state")["tests"]
        assert st["ST5"]["date"] == "2026-12-04" and st["ST5"]["moves"][-1]["reason"] == "need one more day"
        assert st["F3"]["date"] == "2026-12-26"
        j = app.store("journal/" + TOMORROW)
        assert j and any("Change box" in e["text"] for e in j["entries"])


def test_page_mirrors_the_full_schedule_for_the_coaches():
    with tomorrow_app(replies=[]) as app:
        app.settle(9500)
        s = app.store("plan/schedule")
        ids = {t["id"]: t for t in s["tests"]}
        assert ids["F3"]["date"] == "2026-12-27" and ids["F3"]["fixed"] is True
        assert ids["G1A"]["date"] == "2026-12-08" and ids["ST6"]["date"] == "2027-01-05" and ids["E3"]["date"] == "2027-01-06"
        assert s["travel"]["2026-12-28"].startswith("Back from Delhi") and s["travel"]["2027-01-04"].startswith("Back from Delhi")
        assert s["run"]["days"]["2027-01-30"]["kind"] == "off" and s["run"]["days"]["2027-01-10"]["kind"] == "light"


# ---- 2 Dec 2026: the plan to 31 Jan, every piece of work a movable item ----

def plan_app(now, **kw):
    return App(now=now, **kw)


def test_todays_plan_items_are_the_to_do_list_and_ticking_one_records_it():
    with plan_app("2026-12-04 10:00") as app:
        app.settle(800)
        todo = app.page.locator("#day ul.todo")
        t = todo.inner_text()
        assert "GS1 topic 1: art and culture" in t and "CA notes: May" in t and "Answer writing" in t
        assert "Book Delhi travel and stays" in t
        assert "Plan: 9h 30m of 9h 30m" in app.text("#day")
        todo.locator("li", has_text="GS1 topic 1").get_by_role("checkbox").click(); app.settle(600)
        assert app.store("plan/run")["items"]["261204-gs"]["done"] == "2026-12-04"
        assert app.errors == []


def test_moving_a_plan_item_and_missed_work_goes_to_the_list_not_tomorrow():
    with plan_app("2026-12-05 09:00") as app:
        app.settle(800)
        tomorrow_before = sum(x["min"] for x in app.store("plan/run")["items"].values() if x.get("d") == "2026-12-06")
        app.page.click("nav.tabs button[data-v=calendar]"); app.settle(300)
        lst = app.page.locator("#planbox div.planday", has_text="The list")
        assert "Missed 4 Dec" in lst.inner_text() and "GS1 topic 1: art and culture" in lst.inner_text()
        tomorrow_after = sum(x["min"] for x in app.store("plan/run")["items"].values() if x.get("d") == "2026-12-06")
        assert tomorrow_after == tomorrow_before          # never piled onto tomorrow
        # move today's CA item to Monday
        app.page.click("nav.tabs button[data-v=today]"); app.settle(200)
        app.page.locator("#day ul.todo li", has_text="CA notes").get_by_role("button", name="Move").first.click()
        app.page.fill("#rmDate", "2026-12-07"); app.page.dispatch_event("#rmDate", "input")
        assert "Over by" in app.text("#sheetBody")          # Monday is already full: it says so
        app.page.get_by_role("button", name="Move", exact=True).last.click(); app.settle(600)
        it = app.store("plan/run")["items"]["261205-ca"]
        assert it["d"] == "2026-12-07" and it["was"] == "2026-12-05"


def test_fitting_the_list_respects_budgets_deadlines_and_waiting_copies():
    with plan_app("2027-01-11 09:00") as app:
        app.settle(800)
        app.page.get_by_role("button", name="Show the list").first.click(); app.settle(300)   # 11 Dec: the list lives under To do now
        app.page.get_by_role("button", name=re.compile("^Fit the list into")).click(); app.settle(300)
        sheet = app.text("#sheetBody")
        assert "Doesn't fit" in sheet and "waiting" in sheet               # MGP copies wait until they're back
        assert "deadline" in sheet                                           # December work whose deadline passed is named
        app.page.get_by_role("button", name="Put them on those days").click(); app.settle(800)
        items = app.store("plan/run")["items"]
        budget = {"normal": 570, "light": 330, "off": 0}
        for d in ["2027-01-12", "2027-01-13", "2027-01-14", "2027-01-15", "2027-01-16", "2027-01-17", "2027-01-18"]:
            load = sum(x["min"] for x in items.values() if x.get("d") == d and not x.get("drop"))
            assert load <= (330 if d == "2027-01-17" else 570), (d, load)


def test_change_box_moves_plan_items_and_the_chats_can_too():
    reply = dict(FIXED, plan_moves=[{"id": "261202-ca", "to": "list"}, {"id": "261202-gs2", "to": "2026-12-04"}],
                 plan_add=[{"t": "Call the ForumIAS office about the GS3 date", "min": 15, "d": "2026-12-03", "ws": "job"}])
    with tomorrow_app(replies=[reply]) as app:
        app.page.fill("#aiChange", "skip CA today, GS4 topics to Friday, add a call to ForumIAS tomorrow")
        app.page.get_by_role("button", name="Change", exact=True).click(); app.settle(1500)
        assert "[261202-ca]" in app.prompts()[-1]
        items = app.store("plan/run")["items"]
        assert items["261202-ca"]["d"] == "" and items["261202-gs2"]["d"] == "2026-12-04"
        assert any(v["t"].startswith("Call the ForumIAS office") and v["d"] == "2026-12-03" for v in items.values())


def test_the_calendar_of_days_to_31_jan():
    with plan_app("2026-12-02 08:00") as app:
        app.settle(800)
        app.settle(9000)
        s = app.store("plan/schedule")
        days = s["run"]["days"]
        assert days["2026-12-13"]["kind"] == "centre" and days["2026-12-28"]["kind"] == "travel"
        assert days["2027-01-06"]["kind"] == "essay" and days["2027-01-10"]["kind"] == "light" and days["2027-01-31"]["kind"] == "off"
        assert all(v["planned"] <= v["budget"] for v in days.values())
        app.page.get_by_role("button", name="Next day").click()
        # 6 Jan: two essays, each its own Write item
        for _ in range(34):
            app.page.get_by_role("button", name="Next day").click()
        assert "Wed 6 Jan" in app.text("#day h2")
        t = app.page.locator("#day ul.todo").inner_text()
        assert "Write Essay 2" in t and "Write Essay 3" in t and "Essay research for Essays 2 and 3" in t
        # renamed tests and plan fixed points reach Google Calendar
        app.page.wait_for_function("window.__T.mcp.some(c=>c.tool==='update_event'&&c.args.summary==='GS4 part 1 · topics 1, 2, 4, 5, 8')", timeout=8000)
        app.page.wait_for_function("window.__T.mcp.some(c=>c.tool==='create_event'&&c.args.summary&&c.args.summary.startsWith('Mock 1'))", timeout=8000)
        assert app.errors == []


def test_two_days_under_70_percent_makes_today_revision_only():
    with plan_app("2026-12-07 08:00") as app:
        app.settle(800)
        assert "today is revision only" in app.text("#day")
        app.page.get_by_role("button", name=re.compile("^Move today's new learning")).click(); app.settle(600)
        items = app.store("plan/run")["items"]
        assert items["261207-gs"]["d"] == "" and items["261207-gs"]["was"] == "2026-12-07"
        assert items["261207-law"]["d"] == "2026-12-07"      # not new learning: stays


def test_plan_by_work_and_the_guide():
    with plan_app("2026-12-07 10:00") as app:
        app.settle(800)
        app.page.click("nav.tabs button[data-v=calendar]"); app.settle(300)
        app.page.get_by_role("tab", name="By work").click(); app.settle(300)
        ca = app.page.locator("#planbox details.planday", has_text="Current affairs")
        assert "behind: 5" in ca.inner_text() and "0 of 59 done" in ca.inner_text()
        ca.locator("summary").click(); app.settle(200)
        assert "Missed Wed 2 Dec" in ca.inner_text()
        app.page.click("nav.tabs button[data-v=jobs]"); app.settle(300)
        g = app.text("#guide")
        assert "Your day in five steps" in g and "Tap Move" in g
        assert app.errors == []


def test_logging_a_block_clears_a_typed_day_total():
    def edit(seed):
        seed["logs/2026-12-01"] = {"realH": 0, "note": "Rest day", "savedAt": 1}
    with App(now="2026-12-02 15:00", edit=edit) as app:
        app.page.get_by_role("button", name="Previous day").click(); app.settle(300)
        app.page.get_by_role("button", name="+ Log other study").click()
        box = app.page.locator("#sheetBody")
        hrs = box.locator("input[type=number]")
        hrs.first.fill("6")
        if hrs.count() > 1:
            hrs.nth(1).fill("0")
        box.locator("button.primary", has_text="Save").click(); app.settle(800)
        lg = app.store("logs/2026-12-01")
        assert lg.get("realH") is None and sum(b["hours"] for b in lg["blocks"].values()) == 6


RET = {"day1": "2026-07-15", "anchor": {"date": "2026-11-30", "day": 139}, "name": "Retention streak", "log": [],
       "lapses": [{"countedAsReset": False, "note": "his choice: not counted as a reset", "onDay": 114}],
       "rule": "Day N on date D = (D - day1) + 1 unless a reset is logged; a reset he reports starts a new day1."}


def with_ret(seed):
    seed["habits/retention"] = copy.deepcopy(RET)
    seed["journal/2026-12-01"] = {"date": "2026-12-01", "entries": [{"at": 1796100000000, "text": "Mind log: Thought · 4/10 · old one · Did: walked"},
                                                                     {"at": 1796100000001, "text": "Skipped lunch walk"}]}


def test_mind_tab_counts_logs_and_lapses():
    with App(now="2026-12-03 00:30", edit=with_ret) as app:
        app.settle(600)
        assert app.writes("habits/retention") == [] and [w for w in app.writes() if w["path"].startswith("journal/")] == []
        app.page.click("nav.tabs button[data-v=mind]"); app.settle(300)
        t = app.text("#mindpage")
        assert "Day 142" in t and "Wed 15 Jul" in t and "Last lapse: day 114" in t
        assert "old one" in t and "Skipped lunch walk" not in t     # only Mind logs, only this week
        app.shot("mind-empty")
        # needs a type and a strength
        app.page.click("#mindpage button.primary"); app.settle(200)
        assert "Pick Thought" in app.text("#mindMsg")
        app.page.click("#mindpage [data-mt=Craving]"); app.page.click("#mindpage [data-mn='7']")
        app.page.fill("#mindWhat", "Scrolling reels\nin bed"); app.page.fill("#mindDid", "Phone out of the room")
        app.page.click("#mindpage button.primary"); app.settle(400)
        j = app.store("journal/2026-12-03")
        assert j["entries"][-1]["text"] == "Mind log: Craving · 7/10 · Scrolling reels in bed · Did: Phone out of the room"
        assert app.page.input_value("#mindWhat") == ""
        lis = app.page.locator("#mindList li").all_inner_texts()
        assert "Craving · 7/10" in lis[0] and "old one" in lis[1]
        # a second log keeps the first
        app.page.click("#mindpage [data-mt=Lust]"); app.page.click("#mindpage [data-mn='3']"); app.page.click("#mindpage button.primary"); app.settle(400)
        assert [e["text"] for e in app.store("journal/2026-12-03")["entries"]][-1] == "Mind log: Lust · 3/10 · — · Did: —"
        assert len(app.store("journal/2026-12-03")["entries"]) == 2
        app.shot("mind-logged")
        # a lapse that isn't a reset
        app.page.get_by_role("button", name="Log a lapse").click(); app.settle(150)
        assert "Does this count as a reset?" in app.text("#sheetBody") and "That's day 142" in app.text("#sheetBody")
        app.shot("mind-lapse")
        app.page.get_by_role("button", name="No, keep my count").click(); app.settle(400)
        r = app.store("habits/retention")
        assert r["day1"] == "2026-07-15" and r["lapses"][-1] == {"date": "2026-12-03", "onDay": 142, "countedAsReset": False}
        assert r["rule"] == RET["rule"] and r["lapses"][0] == RET["lapses"][0]
        assert "Day 142" in app.text("#mindCount")
        # a reset
        app.page.get_by_role("button", name="Log a lapse").click(); app.settle(150)
        app.page.get_by_role("button", name="Yes, reset").click(); app.settle(400)
        r = app.store("habits/retention")
        assert r["day1"] == "2026-12-03" and r["lapses"][-1]["countedAsReset"] is True and r["anchor"] == {"date": "2026-12-03", "day": 1}
        assert "Day 1" in app.text("#mindCount") and "Day 142" not in app.text("#mindCount")
        assert app.errors == []


def test_sos_coach_gets_the_live_retention_count():
    with App(now="2026-12-03 00:30", edit=with_ret) as app:
        app.page.click("#sosBtn"); app.settle()
        app.page.locator("#sosBody button.sos-choice", has_text="Urge hit").click(); app.settle(200)
        say(app, "urge", {"text": "Ok."})
        ctx = app.page.evaluate("window.__T.chats[0]")["msgs"][0]["content"]
        assert "semen retention: day 142 today, counted live from his page" in ctx and "about 130 days" not in ctx
        assert "Retention: day 142 today (day 1 was 2026-07-15). Lapses logged: day 114 (not a reset)." in ctx
        assert app.errors == []


# ---------- his own stories on the Today card (8 Dec) ----------

MINE_LIB = {"videos": [
    {"id": "old-video", "title": "A video", "gist": "g", "points": ["p"], "use": "u"},     # no 'told': stays in the coaches' bank only
    {"id": "jholi-1", "act": "Act I: The Law of the Jholi", "title": "Palat Ke Teri Jholi: The Boomerang Law",
     "told": "Koi manukh ro raha hai. This universe doesn't lose receipts.", "points": ["Audit what you put out.", "Own the verdict and move."]},
    {"id": "dark-8", "act": "Act III: Execution in the Dark", "title": "Machiavelli vs. The Voice in Your Head",
     "told": "Feelings noted. Feelings ignored. Move.", "points": ["Act while feeling like a fraud."]}]}


def with_lib(seed):
    seed["coach/library"] = copy.deepcopy(MINE_LIB)


def test_his_own_stories_rotate_on_the_today_card_every_other_day():
    with App(now="2026-12-08 09:00", edit=with_lib) as app:
        app.settle(600)
        assert [w for w in app.writes() if w["path"].startswith("coach/")] == []
        t = app.text("#day aside.thought")
        assert "Palat Ke Teri Jholi" in t and "doesn't lose receipts" in t and "Act I: The Law of the Jholi" in t
        assert "Instructions to you:" in t and "Own the verdict and move." in t and "A video" not in t
        assert "Learning:" in t
        app.shot("today-his-story", full=True)
    with App(now="2026-12-09 09:00", edit=with_lib) as app:      # the next day keeps the old stories and science
        app.settle(600)
        t = app.text("#day aside.thought")
        assert "Palat Ke" not in t and "Machiavelli" not in t and "For you:" in t
    with App(now="2026-12-10 09:00", edit=with_lib) as app:
        app.settle(600)
        t = app.text("#day aside.thought")
        assert "Machiavelli vs. The Voice in Your Head" in t and "Act while feeling like a fraud." in t


# ---------- Plan my day checks its own plan once (8 Dec: his rules) ----------

def _slots(rows):
    return [{"start": a, "end": b, "label": l, "type": k} for a, b, l, k in rows]


def test_plan_my_day_sends_back_a_long_desk_stretch_a_short_newspaper_and_a_missing_gym():
    bad = {"lights": "22:00", "summary": "Max day.", "slots": _slots([      # what it gave him on 8 Dec
        ("07:15", "07:35", "Gurbani", "break"), ("07:35", "08:05", "Fresh up and planning", "break"),
        ("08:05", "10:00", "Study block", "study"), ("10:00", "10:30", "Breakfast and newspaper", "news"),
        ("10:30", "12:30", "Study block", "study"), ("12:30", "13:15", "Lunch and short rest", "break"),
        ("13:15", "15:30", "Study block", "study"), ("15:30", "16:00", "Boring break", "break"),
        ("16:00", "16:30", "Study block", "study"), ("16:30", "17:00", "Shower and fruit", "break"),
        ("17:00", "19:00", "Study block", "study"), ("19:00", "19:45", "Dinner, walk and phone", "break"),
        ("19:45", "22:00", "Study block", "study")])}
    good = {"lights": "22:00", "summary": "Fixed.", "slots": _slots([
        ("07:15", "07:35", "Gurbani", "break"), ("07:35", "08:05", "Fresh up and planning", "break"),
        ("08:05", "10:00", "Study block", "study"), ("10:00", "10:50", "Breakfast and newspaper", "news"),
        ("10:50", "11:05", "Break, no phone", "break"), ("11:05", "14:00", "Study block", "study"),
        ("14:00", "14:45", "Lunch and short rest", "break"), ("14:45", "16:00", "Study block", "study"),
        ("16:00", "17:00", "Walk and gym", "break"), ("17:00", "17:20", "Shower and fruit", "break"),
        ("17:20", "19:00", "Study block", "study"), ("19:00", "19:45", "Dinner, walk and phone", "break"),
        ("19:45", "22:00", "Study block", "study")])}
    with App(now="2026-12-08 07:10", replies=[bad, good]) as app:
        app.page.fill("#aiWake", "07:15")
        app.page.get_by_role("button", name="Plan my day").click(); app.settle(1200)
        pr = app.prompts()
        assert "Walk and gym every day from 4:00 to 5:00 pm" in pr[0] and "45–50 min, never under 40" in pr[0]
        assert len(pr) == 2 and "YOUR LAST ANSWER HAD THESE PROBLEMS" in pr[1]
        assert "study and newspaper run 4h 25m in a row from 08:05 to 12:30" in pr[1]
        assert "newspaper slot at 10:00 is only 30 min" in pr[1] and "30-min study block at 16:00" in pr[1]
        assert "walk and gym must be 16:00–17:00" in pr[1]
        segs = app.store("logs/2026-12-08")["ai"]["segs"]
        assert any(s["label"] == "Walk and gym" and s["t"] == 960 for s in segs)
        assert [s["e"] - s["t"] for s in segs if s["type"] == "news"] == [50]
        assert app.errors in ([], ["Failed to load resource: net::ERR_FAILED"])


def test_plan_my_day_keeps_a_good_plan_without_asking_again():
    good = {"lights": "22:00", "summary": "ok", "slots": _slots([
        ("06:00", "06:30", "Gurbani", "break"), ("06:30", "09:30", "Study block", "study"),
        ("09:30", "09:45", "Break, no phone", "break"), ("09:45", "10:35", "Breakfast and newspaper", "news"),
        ("10:35", "10:50", "Break", "break"), ("10:50", "13:30", "Study block", "study"),
        ("13:30", "14:15", "Lunch", "break"), ("14:15", "16:00", "Study block", "study"),
        ("16:00", "17:00", "Walk and gym", "break"), ("17:00", "17:20", "Shower and fruit", "break"),
        ("17:20", "19:00", "Study block", "study"), ("19:00", "19:45", "Dinner", "break"),
        ("19:45", "22:00", "Study block", "study")])}
    with App(now="2026-12-09 05:50", replies=[good]) as app:
        app.page.fill("#aiWake", "06:00")
        app.page.get_by_role("button", name="Plan my day").click(); app.settle(1000)
        assert len(app.prompts()) == 1
        assert app.store("logs/2026-12-09")["ai"]["segs"][1]["e"] == 570


def test_plan_my_day_still_plans_by_his_rules_when_claude_cannot():
    with App(now="2026-12-09 07:10", replies=[]) as app:       # no reply: usage used up / offline
        app.page.fill("#aiWake", "07:15")
        app.page.get_by_role("button", name="Plan my day").click(); app.settle(1200)
        ai = app.store("logs/2026-12-09")["ai"]
        got = [(s["t"], s["e"], s["type"], s["label"]) for s in ai["segs"]]
        assert ai["rules"] is True and "without Claude" in ai["summary"]
        assert (435, 465, "break", "Gurbani") in got and (600, 645, "news", "Breakfast and newspaper") in got
        assert (960, 1020, "break", "Walk and gym") in got and (810, 840, "break", "Lunch") in got
        study = [(t, e) for t, e, k, _ in got if k == "study"]
        assert all(60 <= e - t <= 180 for t, e in study) and all(e - t <= 150 for t, e in study if t >= 1020)
        assert sum(e - t for t, e in study) >= 600 and got[-1][1] == 1320
        assert row(app, "Study block 1").count() == 1


def test_rule_plan_on_a_paper_day_late_start_has_no_gym_clash():
    with App(now="2026-12-08 11:20", replies=[]) as app:       # GS2 part 2 is on 8 Dec in the copied data
        app.page.fill("#aiWake", "11:30"); app.page.fill("#aiLights", "23:00")
        app.page.get_by_role("button", name="Plan my day").click(); app.settle(1200)
        segs = app.store("logs/2026-12-08")["ai"]["segs"]
        kinds = [(s["t"], s["e"], s["type"]) for s in segs]
        assert (720, 765, "news") in kinds and (690, 720, "break") in kinds   # Gurbani, then breakfast and the newspaper
        assert not any(l == "Lunch" for l in [s["label"] for s in segs])        # a noon breakfast is lunch
        assert sum(s["e"] - s["t"] for s in segs if s["label"] == "Rest") <= 60
        assert all(b[0] >= a[1] for a, b in zip(kinds, kinds[1:]))   # in order, no overlaps
        assert kinds[-1][1] == 1380


def test_an_older_copy_of_the_day_does_not_flip_the_timetable_back():
    """8 Dec: his phone flipped Study block 4 between logged and not logged every second (an older copy of the day kept coming back)"""
    new = {"ai": ai_day("2026-12-08", paper=False), "start": 300, "startHow": "ai", "startAt": 1, "savedAt": 1796743251082,
           "blocks": {"s3": {"name": "Study block 5", "what": "Learning GS2 topic 20", "t": 1200, "e": 1290, "hours": 1.5, "at": 1,
                             "tags": [{"k": "learn", "m": 90, "topic": "gs2-20"}]}}}
    old = copy.deepcopy(new); old["blocks"] = {}; old["savedAt"] = new["savedAt"] - 40 * 60000
    with App(now="2026-12-08 20:50", edit=with_day("2026-12-08", new)) as app:
        app.settle(600)
        r = lambda: row(app, "Study block 5").inner_text()
        assert "GS2 topic 20" in r()
        for i in range(3):
            app.ext("logs/2026-12-08", old); app.settle(150)
            assert "GS2 topic 20" in r(), "flipped back to the old copy"
            app.ext("logs/2026-12-08", new); app.settle(150)
            assert "GS2 topic 20" in r()
        newer = copy.deepcopy(new); newer["savedAt"] += 5000                                   # a real later change still shows
        newer["blocks"]["s1"] = {"name": "Study block 1", "what": "Learning GS2 topic 18", "t": 330, "e": 480, "hours": 2.5, "at": 2,
                                 "tags": [{"k": "learn", "m": 150, "topic": "gs2-18"}]}
        app.ext("logs/2026-12-08", newer); app.settle(200)
        assert "GS2 topic 18" in row(app, "Study block 1").inner_text() and "GS2 topic 20" in r()


def test_system_map_sits_at_the_end_of_the_log_tab_and_its_boxes_tap():
    for size, name in (((393, 852), "phone"), ((1440, 900), "mac")):
        with App(now="2026-12-11 09:00", size=size) as app:
            app.settle(500)
            if size[0] < 1024:
                app.page.click('.tabs button[data-v="log"]')
                app.settle(200)
            t = app.text("#logpage")
            assert t.index("Last seven days") < t.index("How it fits together")
            for w in ("Mains Run page", "SOS app", "Notion", "Drive food sheet", "/test-lessons", "/daily-4", "9 PM coach and Sunday review"):
                assert w in t
            assert app.page.locator("#logpage .sm-cap").is_hidden()
            app.page.click('#logpage .sm-box[data-k="notion"]')
            cap = app.page.locator("#logpage .sm-cap")
            assert cap.is_visible() and "Test analysis" in cap.inner_text() and cap.locator("a").count() == 3
            app.page.click('#logpage .sm-box[data-k="tl"]')
            assert "/test-lessons" in cap.inner_text() and "Notion" not in cap.inner_text()
            app.page.click('#logpage .sm-box[data-k="tl"]')
            assert cap.is_hidden()
            assert app.page.locator('#logpage a.sm-box[href^="https://parry911.github.io/sos"]').count() == 1
            app.page.click('#logpage .sm-box[data-k="coach"]')
            app.page.locator("#logpage .sysmap").scroll_into_view_if_needed()
            app.page.locator("#logpage .sysmap").screenshot(path=str(app.shot("sysmap-" + name).parent / ("sysmap-" + name + ".png")))
            app.page.emulate_media(color_scheme="dark")
            app.settle(100)
            app.page.locator("#logpage .sysmap").screenshot(path=str(app.shot("sysmap-" + name + "-dark").parent / ("sysmap-" + name + "-dark.png")))
            assert [e for e in app.errors if "Failed to load resource" not in e] == []   # that one is the harness blocking an outside file, on every page load


def test_hidden_tabs_mind_in_sos_list_under_todo_week_stats_on_log_and_the_hud():
    for size, name in (((393, 852), "phone"), ((1440, 900), "mac")):
        with App(now="2026-12-11 09:00", size=size) as app:
            app.settle(600)
            vis = app.page.evaluate("()=>[...document.querySelectorAll('.tabs button')].filter(b=>!b.hidden&&b.offsetParent).map(b=>b.dataset.v)")
            assert "calendar" not in vis and "law" not in vis and "mind" not in vis and "log" in vis and "jobs" in vis
            assert app.page.locator("#alerts .alert").count() == 0
            hud = app.text("#band .hud")
            for w in ("HOURS SINCE 9 NOV", "THIS WEEK", "STREAK"):
                assert w in hud.upper()
            app.page.locator("#band").screenshot(path=str(app.shot("hud-" + name).parent / ("hud-" + name + ".png")))
            # the list opens under To do
            btn = app.page.locator("#day button", has_text="Show the list")
            if btn.count():
                btn.first.click(); app.settle(200)
                assert app.page.locator("#day button", has_text="Hide the list").count() == 1
            # the Law counter opens the topics in a sheet
            app.page.locator("#day button", has_text="Topics").first.click(); app.settle(200)
            assert "Law Optional pipeline" in app.text("#sheetBody")
            app.page.keyboard.press("Escape"); app.page.evaluate("()=>{document.getElementById('sheetOv').hidden=true}")
            # week stats on Log
            if size[0] < 1024:
                app.page.click('.tabs button[data-v="log"]'); app.settle(200)
            t = app.text("#logpage")
            assert "Distraction-free learning" in t and "Legend days" in t and "This week, Mon–Sat" not in t
            # Mind in SOS
            app.page.click("#sosBtn"); app.settle(200)
            app.page.locator("#sosBody .sos-choice", has_text="Mind").click(); app.settle(300)
            assert "Quick log" in app.text("#sosBody") and app.page.locator("#sosBody #mindpage").is_visible()
            app.page.locator("#sosSheet").screenshot(path=str(app.shot("sos-mind-" + name).parent / ("sos-mind-" + name + ".png")))
            app.page.click("#sosClose"); app.settle(200)
            assert app.page.locator("#sosBody #mindpage").count() == 0 and "I can't study" in app.text("#sosBody")
            app.page.click("#sosClose"); app.settle(200)
            assert [e for e in app.errors if "Failed to load resource" not in e] == []


def test_learning_line_shows_with_its_own_story():
    lines = json.loads(pathlib.Path("/home/claude/work/lines.json").read_text()) if pathlib.Path("/home/claude/work/lines.json").exists() else {
        "focus": [{"t": "This universe doesn't lose receipts, so fill today with care.", "src": "jholi-1-boomerang", "from": "your story: Palat Ke Teri Jholi"},
                  {"t": "Your brain is sharpest after waking.", "src": "huberman-habits", "from": "Huberman Lab, habits"}]}
    def edit(seed):
        with_lib(seed); seed["coach/lines"] = copy.deepcopy(lines)
        for x in seed["coach/lines"]["focus"]:   # the test library uses short ids
            x["src"] = {"jholi-1-boomerang": "jholi-1", "dark-8-machiavelli": "dark-8"}.get(x.get("src"), x.get("src"))
    with App(now="2026-12-08 09:00", edit=edit) as app:      # his own story day: Palat Ke Teri Jholi
        app.settle(600)
        card = app.page.locator("#day aside.thought")
        t = card.inner_text()
        assert "Palat Ke Teri Jholi" in t and t.count("Learning:") == 1
        assert t.index("Instructions to you:") < t.index("Learning:") and "receipts" in t[t.index("Learning:"):]
        card.screenshot(path=str(app.shot("learning-own").parent / "learning-own.png"))
    with App(now="2026-12-09 09:00", edit=edit) as app:      # a built-in story day: the line sits on top with its source
        app.settle(600)
        card = app.page.locator("#day aside.thought")
        t = card.inner_text()
        assert t.count("Learning:") == 1 and "· from " in t
        assert t.index("Learning:") < t.index("For you:")
        card.screenshot(path=str(app.shot("learning-top").parent / "learning-top.png"))


# ---------- 18 Dec: split blocks keep their minutes; a block can be marked missed ----------
def test_split_block_blank_part_gets_the_rest_of_the_time():
    with tomorrow_app() as app:
        row(app, "Study block 3").locator(".nm").click()
        sb = app.page.locator("#sheetBody")
        sb.get_by_role("button", name="Split this block").click()
        sb.locator(".chips button", has_text="Newspaper").click()
        sb.locator(".chips button", has_text="Answer writing").click()
        sb.get_by_label("Minutes of Newspaper").fill("60")
        assert "gets the rest" in sb.inner_text()
        app.shot("split-sheet")
        sb.locator("button.primary", has_text="Save").click(); app.settle()
        tags = {g["k"]: g["m"] for g in app.store("logs/" + TOMORROW)["blocks"]["s2"]["tags"]}
        assert tags == {"news": 60, "write": 90}


def test_old_split_blocks_with_zero_minutes_read_as_an_even_split():
    log = {"ai": ai_day(), "start": 300, "startHow": "ai", "startAt": 1, "savedAt": 1,
           "blocks": {"s1": {"name": "Study block 1", "t": 330, "e": 480, "hours": 3, "items": [], "topics": {}, "at": 1,
                             "what": "Newspaper + Answer writing",
                             "tags": [{"k": "news", "m": 0, "split": True}, {"k": "write", "m": 0, "split": True}]}}}
    with App(now=TOMORROW + " 10:00", edit=with_day(TOMORROW, log)) as app:
        app.page.click("nav.tabs button[data-v=log]"); app.settle(300)
        txt = app.page.locator("[data-view=log]").inner_text()
        assert "Writing 1h 30m" in txt and "Newspaper 1h 30m" in txt and "Not tagged" not in txt


def test_mark_a_block_missed_without_logging_time():
    with tomorrow_app() as app:
        r = row(app, "Study block 1")
        r.get_by_role("button", name="Minutes studied in Study block 1").click()
        r.get_by_role("button", name="Missed").click(); app.settle()
        lg = app.store("logs/" + TOMORROW)
        assert "s1" in (lg.get("lost") or {}) and "s1" not in (lg.get("blocks") or {})
        assert "Missed" in row(app, "Study block 1").inner_text()
        app.shot("missed-row")
        row(app, "Study block 1").get_by_role("button", name="Undo").click(); app.settle()
        assert "s1" not in (app.store("logs/" + TOMORROW).get("lost") or {})
