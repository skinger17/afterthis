# Spike: build the afterthis Shortcut by hand

Apple doesn't let us ship a ready-made Shortcut file from a repo, so build it once in the Shortcuts app. About 10 minutes. Everything runs on your phone.

**Not yet checked on a real device.** Note each step that doesn't match what you see.

1. Shortcuts → **+** → name it `afterthis`.
2. **Get Clipboard**.
3. **Get Dictionary from Input** (input: Clipboard).
4. **Get Dictionary Value** → key `anchor`. Repeat for `action`, `minutes`, `alert`.
5. **Find Calendar Events** where:
   - Title **contains** `anchor` value
   - Start Date **is in the next** 7 days
6. **Repeat with Each** item in Calendar Events:
   1. **Adjust Date**: add `minutes` value minutes to *Repeat Item → End Date*.
   2. **Add New Event**:
      - Title: `afterthis: ` + `action` value
      - Start: *Repeat Item → End Date*
      - End: *Adjusted Date*
      - Calendar: a calendar of your own (create one called "afterthis" so it's easy to remove)
      - Alert: "At time of event" if `alert` is true, otherwise none
7. End Repeat. Add **Show Notification**: "Added N afterthis events".

## The test (what "spike passed" means)

- [ ] Page added to Home Screen opens without the Safari toolbar ("Opened as: Home-screen web app").
- [ ] Copy → run Shortcut → events appear right after each matching event this week.
- [ ] Run it twice: note whether it creates duplicates (it will in v0; we need a fix).
- [ ] Open the icon again after 8+ days: plan still there, "First saved" unchanged.
- [ ] Persistent storage line says "granted" in the home-screen app.
