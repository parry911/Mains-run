# Rebuild progress (keep updated; survives chat compaction)

Decisions (Perry, 25 Nov 2026): hidden features (Re-plan, Change box, Build my day UI) stay OUT; one-day trial page before switch; private repo parry911/Mains-run.
Plan doc: https://claude.ai/artifact/NuJ8GqKe3wQ814HoLfkYMu

## Legacy capture (legacy/parts -> legacy/index.html)
Live page version 1795624616-3cfc, 2551 lines. Parts are copied from reads at mixed versions, then patched by legacy/apply_edits.py:
- p01 1-300 @3cfc, p02 301-379 @3cfc, p03 380-639 @5e8d (needs li edit), p04 640-969 @4fb1 (needs dayPlan edit), p05 970-1299 @4fb1 (needs aiSegs/aiContext/cleanPlan edits)
- p06-p09 done. legacy/assemble.py re-applies edits_A/B/C.json (each must match once) -> legacy/index.html = live 3cfc: 2551 lines, 253,369 bytes, both scripts parse. DONE 25 Nov 22:45 IST.

## Status, 25 Nov ~23:15 IST
- src/ split; tools/build.py -> dist/index.html (2,470 lines). 27 tests in test/test_app.py pass on dist; 10 fail on legacy
  (7 = features that never existed on Plan-my-day days, 3 = the stale-copy overwrite bugs).
- Same-timetable check: legacy vs new Copy-timetable text identical for all 56 days (read-only mode).
- Trial artifact: slug 01741787-5ba7-4bb8-bf61-39b8163715b4, https://claude.ai/artifact/1BQnAuAmJyUSNoUKNfzcdy
  (contract 0.2.99, db/dictation/sample/user, NO mcp so no calendar). First open copies dist/trial/seed.json (24 records,
  backup incl. the 22:30 coach writes) into its own db, plan/state last.
- TODO after Perry opens the trial: db_list the trial to confirm 24 records, then republish without seed.json (remove).
- Switch (step 4): publish dist/index.html onto d0f18cb9-e778-4b34-aaeb-18c53ea168ca with publish_files (keep contract 0.2.96,
  outside guests -> may need shared_live per refusal), quiet time, not near 22:30. Old version = 1795629511-837b (restore; = 3cfc + edits_D).

## Behaviour changes in the rebuild (all tested)
- One shared step (finishDay) after every timetable source; one timetable screen (timetableView) for every day.
- Plan-my-day days: tap a row to log topics/time (openBlockLog) or change a slot (written into ai.segs, Undo works);
  lights out editable (after-midnight handled); paper tick opens "Did you write?" and marks the test written;
  "+ Log other study"; logged blocks no longer in the plan are listed.
- Field-level saves (DOCS/diffOps/applyOps/saveDoc in 29-writes): fresh get, apply this page's changes, update touched fields.
- Food/journal/study/coach-memory writes keep fields they don't know.
- SOS button hidden while a sheet is open (it covered Save).
- Removed unreachable code: dayLine, openBuild, openReplan, setStart, idealText, asleepDraft, defaultAsleep, idealStart.

## Next
1. test/ harness: stub window.claude (db with get/set/update/onSnapshot, user.isOwner, sample, mcp, dictation=null) seeded from backup/; Playwright at 393x852 with clock fixed.
2. src/: split legacy into modules + tools/build.py that concatenates them back; first prove build(src) == legacy byte-for-byte.
3. Rebuild changes (keep look and words): drop hidden UI (dayLine, openReplan, openBuild, SOS food()), keep buildCustom for old custom days; one pipeline for every timetable; field-level saves; log-with-topics on Plan-my-day rows.
4. Tests for checklist + old-bug cases; trial artifact (calendar sync OFF, data copied); switch after Perry's OK.

## Coaches (25 Nov 23:27 IST)
- Nightly coach (trig_01V8mZsUjCR8yYtmPsXdDPS9) and Sunday review (trig_0136ApBajYzfefQ5heLbS2Ap) now also log hours
  into logs/<date>.blocks (slot id from ai.segs, or "x<ms>" Other study), clear realH like the page does, ask on mismatches,
  and note "Page issue: <date>: ..." in coach/memory notes; the Sunday review lists the week's page issues.
- Until the switch, the old page's whole-doc saves can overwrite a coach-added block if a stale copy is open (Perry told).
- 25 Nov 23:30: live page edited (edits_D): in-page chats count hours like the page (realH, else all blocks except nostudy;
  newspaper counts). Live version now 1795629511-837b; legacy/assemble.py reproduces it. Sunday review told newspaper counts.
  Trial republished 1795629609-ea82.

## SWITCHED 26 Nov 08:40 IST
- Live page d0f18cb9 now = dist/index.html, version 1795662653-677a (previous 1795629511-837b = legacy/index.html; restore = republish legacy).
- Copied trial logs/2026-11-26 (Plan-my-day timetable + Study block 1 1.5 h) into real data before switching.
- Trial artifact and the Claude planning doc deleted at Perry's request; plan kept in docs/rebuild-plan.md, trial build via tools/trial.py.

## Mind tab (3 Dec 2026, live 1796237143-4e19)
- New tab "Mind" (src/26c-the-mind-tab.part, nav button + section in 01, CSS at the end of 01's style block).
- Day count = (today - habits/retention.day1) + 1, live via onSnapshot. Quick log (Thought/Craving/Lust, 1-10, what's happening, what I did)
  appends "Mind log: <type> · <n>/10 · <text> · Did: <did>" to journal/<today>.entries (update entries only, or set {date,entries}).
- Log a lapse: sheet asks "Does this count as a reset?"; appends {date,onDay,countedAsReset} to habits/retention.lapses; a reset also sets
  day1 = lapse date and anchor {date, day:1}.
- This week (Mon to today): Mind log entries from journal/<date>, newest first.
- SOS coach: BRIEF has [[RETENTION]], filled by brief() from RET, which context() sets from habits/retention; context adds a "Retention: day N" line.
- Tests: test_mind_tab_counts_logs_and_lapses, test_sos_coach_gets_the_live_retention_count (test_trial_... was already failing before this change).
- Coaches recreated 3 Dec with full powers (repos Mains-run, sos, GS3-flashcards, st-flashcards; change the page/SOS/sites in-run after one freeze
  question; "Mind log:" -> journal; lapses -> habits/retention): Nightly coach trig_015jVSKac3bUoH6YTDMEmFzh (Mon-Sat 9 pm IST),
  Sunday weekly review trig_01N3FeyhWW1JwKFCBYDa5Kic (Sun 5:39 pm IST). Old trig_01V8mZsUjCR8yYtmPsXdDPS9 / trig_0136ApBajYzfefQ5heLbS2Ap deleted.

## His stories on the Today card (8 Dec 2026, live 1796699123-dd7b)
- src/ first re-synced with the live page (the 5 Dec versions published from the second account); build == live byte-for-byte before the change.
- coach/library entries with `told` (his own 9 pieces in three Acts, 8 Dec) load into MINE (33-sync) and take the Today thought card's story slot
  every other day from 8 Dec (15-...part); the other days keep the built-in stories and science. Card shows act, title, the told text, "Instructions to you".
- coach/lines.focus (the "Learning:" line) is English only (his rule, 8 Dec).
- Test: test_his_own_stories_rotate_on_the_today_card_every_other_day. 15 older tests already fail on the 5 Dec live page (they predate those versions); unchanged.

## Planner fixes (8 Dec 2026, live 1796708109-55fc)
- Checked the last week's plans: newspaper always 30 min on hard/max days (BOOK0 said "30 min on heavy days"); the newspaper slot was treated as a break,
  so 8 Dec had 08:05-12:30 at the desk (4h25m) with no break; 30-min study fragments before the gym (2, 4 Dec); first-half blocks split 2 h + 1.5 h with 10-min gaps;
  7 Dec's re-plan put study at 16:45 over his 4-5 pm gym.
- BOOK0 (his day rules): newspaper 45-50 min, never under 40, and it is desk time, not a break; max 3 h of study + newspaper without a break; gym 4-5 pm daily
  (shower and fruit right after; paper days too unless the paper is at that time); blocks 2.5-3 h before lunch, 1.5-2.5 h after, never over 3 h or under 1 h.
- planIssues also flags: desk runs over ~3 h, newspaper under 40 min, blocks over 3 h or under 1 h, a missing 4-5 pm gym (unless he says no gym).
  Plan my day now uses the same model as the Change box and sends its plan back once with the problems named (the Change box already did).
- Tests: test_plan_my_day_sends_back_..., test_plan_my_day_keeps_a_good_plan_without_asking_again.

## Planner without Claude, shower days (8 Dec 2026, live 1796709798-5f2d)
- His rules: blocks 2.5-3 h before the gym (not "before lunch"); no shower-and-fruit slot (shower about every second day, he says "shower today"
  when planning -> 20 min before the 4 pm gym); lunch 30 min, fruit there.
- rulePlan(): when Claude can't plan (usage used up, offline, any error), Plan my day plans the day by his rules without Claude (Gurbani unless done,
  newspaper 45 min at 10 or first after a 9:30+ start with a break after, lunch 1:30 unless breakfast was late, gym 4-5, dinner 7-7:45, paper 2:30+ on a
  paper day; gaps become blocks <=3 h before the gym and <=2.5 h after, 15-min breaks). Saved as ai with rules:true and a summary saying so.
  The Change box still needs Claude; its error now says to tap rows to change times.
- Tests: test_plan_my_day_still_plans_by_his_rules_when_claude_cannot, test_rule_plan_on_a_paper_day_late_start_has_no_gym_clash.

## Thought box: gold bel (8 Dec 2026, live 1796713138-2c1d)
- His pick (sketch 1, "more luxurious gold" + a background): metallic gold gradient vine (SVG corner piece + foot sprig, joined by a CSS gold stem),
  black-velvet background with soft gold light top-right and bottom-left and a faint gold jaali pattern fading in from the top-right; ivory silk in light mode.
  Labels ("From your tests", "Instructions to you", "Learning") in gold gradient text. The vine draws itself once per page load (not with reduced motion).

## Fix: timetable flicker (8 Dec 2026, live 1796750945-908f)
- His screen recording (8:50 pm): Study block 4 flipped between logged and not logged about once a second. The stored day was steady (version 20,
  block logged) and a fresh page didn't flicker, so an older copy of the day kept being handed to the page's logs listener.
- 33-sync: the logs listener now ignores a copy of a day it has already moved past (same content seen before, unless its savedAt is newer)
  and a copy whose savedAt is more than a minute older than the newest seen. Real later changes (coaches, other devices) still come through.
- Test: test_an_older_copy_of_the_day_does_not_flip_the_timetable_back (fails without the fix).

## System map on the Log tab (11 Dec 2026, live 1796960881-27f5)
- "How it fits together" at the end of the Log tab (23-...part: sysMap(), its CSS injected once as #sysmapCss): four dashed tiers
  (where you act / where things are kept / recipes you start in a chat / runs by itself) with arrows; SOS and the Drive food sheet
  open directly, the other boxes show a one-line caption (Notion's has links to ALL GS, Test analysis and Topper Bank).
- Published with edit_version straight onto the live page, because the live page has the 10 Dec fix (tick flicker, unticks not
  saving; live 1796895250-7cf2) that was published from a chat's working copy. That fix was brought into src/ the same day
  (29-writes, 33-sync, 19-writes), so src/ builds byte-for-byte to the live page again.
- Test: test_system_map_sits_at_the_end_of_the_log_tab_and_its_boxes_tap (phone 393 and Mac 1440 widths, light and dark).

## Hidden parts, Mind in SOS, the HUD (11 Dec 2026, live 1796964033-fdf5)
- One switch, HIDE in 02-script-start.part (also window.MR_HIDE for the SOS script): "tab:calendar", "tab:law", "tab:mind",
  "alerts", "speed". Take a key out to bring that part back. Hidden tab buttons stay in the HTML; setView() never lands on them.
- Plan tab hidden: Today's To do footer shows "Show the list" (the list, via runListUl() shared with the Plan tab, plus
  "Fit the list into ..." and "+ Add to the list"); the Log tab shows the Plan tab's "This week" stats (weekBlock(), shared).
- Law tab hidden: the Law counter's "Topics" opens the same ticks in a sheet (openLawSheet()).
- Mind tab hidden: "Mind" is the first SOS option; window.mrMind() moves the #mindpage section into the sheet and
  window.mrMindHome() moves it back (on Back, Close and every menu()). Same data and saving.
- Overdue-paper alerts and the Learning speed card hidden.
- HUD: hudRow() in 13-render, a row of four tiles in the header under the day's numbers: hours since 9 Nov with the next
  milestone, this week against the best earlier week, a 30-minute study streak (off, travel and wedding days don't break it),
  and the next paper's topics learnt at least once. Colours are the header's own (hero, hero-gold).
- claude:search meta added to the head.
- Tests: test_hidden_tabs_mind_in_sos_list_under_todo_week_stats_on_log_and_the_hud; test_fitting_the_list now uses Today's list;
  test_overdue_test_alert and test_weeks_tap_a_day_opens_it skip while their parts are hidden. Failures that predate today
  are unchanged (same set as the 10 Dec live page).

## No move counting (11 Dec 2026, live 1796964269-fa93)
- Sectionals matter less than daily answer writing and the Delhi tests (his words), so the Tests tab header shows only papers
  written, and the week stats swap "Tests on date" and "Moves" for "Papers written" and "Legend days".

## Learning line above the story (11 Dec 2026, live 1796964482-b4a0)
- coach/lines.focus rotates apart from the story, so under a story it read as that story's lesson. It now sits at the top of the
  thought card with "From your tests:". The card's look is unchanged (he likes the current theme: green ticks, golden hints;
  he turned down the card restyle mock-up on 11 Dec).

## Learning lines with their own story (11 Dec 2026, live 1796964701-19a1)
- coach/lines.focus items can be {t, src, from}: src = the coach/library id the line came from. On the day the card shows that
  story (his own stories, every other day), its line sits under the story; otherwise the day's line sits at the top with
  "· from <source>". Plain strings still work (shown at the top, no source).
- The 22 lines were rewritten the same day as warm, flowing sentences (he found the old ones staccato) and each tagged to its
  library story (coach/lines version 6).
- Test: test_learning_line_shows_with_its_own_story.

## Made more beautiful in his own theme (11 Dec 2026, live 1796965624-a6f3)
He turned down a card restyle (he likes the theme: green ticks, golden hints), then asked for these, all in the same palette:
- The Gurbani line is an invocation at the top of the header: Ik Onkar with a halo, the line in shining gold (Noto Serif
  Gurmukhi), a fine gold ornament, the meaning in Cormorant Garamond italic, the source under it (13-render renderBand, .gb-*).
- The dawn sky follows the IST clock: night, Amrit Vela, sunrise, day (the original gradient), evening (.dawn.sky-*).
- A curl of the gold vine on the top-right corner of To do and Next paper (vine() in 15-...part).
- Next paper topics: the three pass dots are diyas that light up per pass (CSS only).
- Tests: the kind bar is a flag, gold, green once written, bigger for Delhi papers (li classes wr/dl).
- Log: Last seven days is a small gold ridge with a flag on legend days, and tappable day cells (weekRidge() in 23-...part).
- Week stats numbers in the header's tall display digits.
- Gentle motion (tab fade, sheets slide up, a slow shine on the Gurbani line) and a gold-and-green bloom on every tick,
  all off under prefers-reduced-motion.
- Full suite: no new failures (the 17 that fail are the same as on the 10 Dec live page).

## Fixes after his look (11 Dec 2026, live 1796965979-6a2e)
- The corner vines collided with the section notes ("0 of 2 done", the paper date): removed (vine() and .vined gone).
- Tests on wide screens: the flag override had forced two grid columns, so the buttons fell into the narrow flag column. Now
  18px 1fr auto, and 18px 1fr only under 520px, as the original layout had.

## Bars back under the ridge (11 Dec 2026, live 1796966142-749f)
- Last seven days: the gold ridge, then the original bar list (day, bar, hours, trophy, tap to open); the ridge's own day cells
  went. The ridge is now drawn through every point (Catmull-Rom), so the dots sit on it.

- 18 Dec 2026: split blocks no longer save 0 minutes: a part left blank gets the rest of the block's time, shared evenly (tagsOf; old split blocks from 12, 13 and 17 Dec read as an even split). New "Missed" button (minutes row) and "Missed this block" (log sheet) mark a block missed without logging time; it shows "Missed" with Undo. Tests added.
