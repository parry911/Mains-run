# Prelims page overhaul: planned for Sun 10 Jan 2027

Saved 11 Dec 2026. On 10 Jan, after the run review, tell Claude:

> Read docs/prelims-overhaul.md in my Mains-run repo and build it.

Run the build from the second Claude account. The run review and the Sunday review both run on the main account that day, and the 6 Dec Sunday review failed because that account had run out of usage.

The `#` numbers refer to a friend's "Study command centre: feature catalogue" (51 features). Attach that PDF on the day if it's handy. Everything below is adapted to UPSC prelims.

## Ground rules for the build

- The Mains Run page is a Claude artifact (slug `d0f18cb9-e778-4b34-aaeb-18c53ea168ca`) built from `src/*.part` by `tools/build.py` into `dist/index.html`. Follow `REBUILD.md`: first check the repo matches the live page, then test, take a phone-size screenshot and publish once.
- Keep every existing feature and all data unless Perry says otherwise. Ask him before changing anything that's already there.
- Never assign subjects or topics to study blocks. Anything "due" shows as a list, not in the timetable.
- Context: prelims is Sun 23 May 2027. From 11 Jan he does current affairs (about 3 h a day), CSAT (1.5 h a day), collation and a subject cycle (polity 20–23 Jan, modern history 26–28 Jan). Mocks are on 24, 25 and 29 Jan, and 30–31 Jan are break days. The plan already has "Make the run page for Feb–May" on 29 Jan.
- Decide with Perry on the day:
  - Does this replace the 15 Jan item "Build your mock-score skill"? The mock room and Error Lab below cover it.
  - Does this page carry on through May?

## Part A: prelims practice

1. **Question sets (#15–16).** Claude writes MCQ sets into the page's data.
   - Each question has options, the answer, an explanation, subject, topic, tags (e.g. "numbers" for dates and counts), and optionally a PYQ year and a "disputed" flag.
   - Set types: PYQ set, trap drill (a short set on things that get confused), topic quiz, mock.
   - Sources: Professor SP's daily PDFs, PYQs, PRELIMS POINTERS.
2. **Practice list (#21).** All sets by subject, with average accuracy, last result and "not attempted".
3. **Start from the task (#17–18).** A plan item's Start button opens its set, and finishing every question ticks the item. Mocks are ticked by hand.
4. **Quiz run and result (#19–20).**
   - The run is timed, uses UPSC negative marking (take the scheme from the current notification) and has a "Not sure" tick on every answer.
   - The result shows accuracy, net score, marks lost to negative marking, time used and a breakdown by subject, plus a review mode with each explanation.
5. **Retry Deck (#22–26).**
   - A question enters the deck when it's answered wrong, skipped or marked "Not sure".
   - It leaves after two sure, correct answers on two different study days. A miss resets the count.
   - Daily run: a slider for how many (default 25), oldest misses first.
   - Each result is tagged leaving, one more to go, or stays.
   - A question can be removed with a reason (badly framed / not needed), with undo.
6. **Error Lab (#27).** Every miss in one place, by subject, each with a one-tap reason: didn't know, misread, number or date, confused two things, overthought. It shows whether marks are being lost to knowledge or to exam technique.
7. **Mock room (#28–30).**
   - Full exam conditions: the clock doesn't pause, reminders come at 60, 30 and 10 minutes left, and answers auto-submit at 0.
   - Answer-sheet mode: he marks on a paper OMR sheet and is asked to check against it every 10 questions.
   - A chart of mock scores.
8. **PYQs first, then spaced passes (#10–13), for the subject cycle.**
   - Attempt a PYQ set cold before reading.
   - After reading, passes fall due at +1, +3, +7 and +14 days.
   - They show as dots and a "due" list, never placed into study blocks.

## Part B: design and motivation (Perry wants these)

9. **Themes (#48).** A set of colour themes, including "match device", saved across devices.
10. **Hours band (#36).** Total hours since the run began (9 Nov 2026), with milestone dots.
11. **Milestone cards (#44).** A card with a line of encouragement when he crosses an hours milestone, shown once across all devices.
12. **Your study week (#39).**
    - Bars for Monday to Sunday against each day's budget, shown as a dotted goal line.
    - The week's total, the best day, and the best earlier week to beat.
13. **Every study day calendar (#40).** One square per day up to 23 May, coloured by hours against that day's goal.
14. **Streak (#42).** A study streak: 30 minutes a day keeps it alive, and planned days off don't break it. Keep it separate from the Mind tab's day count.
15. **Projected rank (#43).** A rank that improves as planned work is ticked and quiz averages rise. Agree the formula with Perry.
    - The catalogue's version: progress = planned hours of ticked tasks ÷ all planned hours, and rank = 1 + ceil(999 × (1 − progress)²).
    - It adds one place for every 2 points the topic-quiz average is below 80%.
16. **Badges (#45).** For example: one per subject cleared, perfect trap drills, number questions right, the first full mock, and 7- and 21-day streaks. Agree the names with Perry.

## Already on the page (keep)

- The day plan and day kinds, and missed work going to the list
- The Sunday re-plan
- The 10, 11 and 12-hour rewards (like #35)
- Thought for the day (#46) and the coach's notes (#47)
- Sync and tested publishing (#50–51)

## Left out

- The bedtime cut-off (#38). Ask Perry whether he wants it.
