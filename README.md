# afterthis

Better leaders, one habit at a time.

**Status: designed, building version 0.1.** Nothing here is ready to use yet.

## What it does

You pick one thing good leaders do, such as asking better questions in your 1:1s. You tie it to a meeting that's already in your calendar ("after this, I…"), decide what you'll do in the weeks that meeting doesn't happen, and answer one question on Sunday. Calendar alerts help at first, then go quiet, then stop. When the habit runs without you having to remember it, it graduates and you pick the next one.

## How it behaves

- One habit at a time.
- No streaks to break and nothing to tick off each day.
- It never stores people: no names, no notes about anyone on your team.
- It's for the leader and never about the leader. There's no view for your manager or HR.
- Everything stays on your phone. No account, no server, no tracking.
- Free and open source.

## What ships when

**0.1, the core loop**
- six leadership habits to start from
- make it small, plus a backup plan for missed weeks
- a calendar file you add to Outlook, Google or Apple Calendar on any phone
- the Sunday question, "what got in the way?", fading reminders and graduation
- save and restore your data as one small file

**Later, if early users ask for it**
- short guides on 1:1s, coaching, feedback and team safety
- a starting-point check on how you lead today
- progress you can see, and suggestions with a reason attached
- an optional Apple Shortcut, and possibly an iPhone app

The detail is in [docs/roadmap.md](docs/roadmap.md).

## The research behind it

- Plans tied to a cue ("after X, I do Y") help people follow through: Gollwitzer and Sheeran, 2006.
- Reminders help you repeat a behaviour but can slow it becoming automatic: Stawarz, Cox and Blandford, CHI 2015. That's why the reminders fade.
- One missed day barely affects forming a habit; it took 66 days on average, with a wide range: Lally and colleagues, 2010.
- The habits draw on Google's Project Oxygen research on what effective managers do.

## What's here today

- `app/index.html`: the first working version, a question journal. After a 1:1, note the question worth keeping; on Sunday, make one better and pick one to try next week. Add it to your home screen. Everything stays on your phone.
- `tests/smoke.py`: a browser test of the main flows
- `tools/csp-hash.py`: updates the page's security policy after a script change
- `spike/`: early experiments, kept for reference

## Licence

MIT. See [LICENSE](LICENSE).
