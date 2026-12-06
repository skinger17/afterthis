#!/usr/bin/env python3
"""Browser smoke test for app/index.html. Usage: python3 tests/smoke.py [out_dir]"""
import json, os, sys, tempfile
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file://" + os.path.join(ROOT, "app", "index.html")
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp()
fails = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    ctx = b.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True)
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(URL)
    check(pg.locator("h1").inner_text().startswith("Better leaders"), "home renders")
    pg.screenshot(path=f"{OUT}/1-home-empty.png", full_page=True)

    # capture with a name: nudge first, then save on second press
    pg.click("text=After a meeting: note a question")
    check(pg.locator("h1").inner_text() == "Note a question", "capture view")
    pg.fill("#q", "What would make this easier for you, Priya?")
    pg.click("button[type=submit]")
    check(pg.locator("#namehint").is_visible() and "Priya" in pg.locator("#namehint").inner_text(), "name nudge shown")
    for txt, expect in [("Priya, what would help?", "Priya"), ("What did Priya’s team need?", "Priya"), ("How is Zoë doing?", "Zoë"), ("Ask Jo about it?", "Jo"), ("What would help you most?", None), ("So, what's next?", None)]:
        pg.goto(URL + "#home"); pg.goto(URL + "#capture")
        pg.fill("#q", txt); pg.click("button[type=submit]")
        vis = pg.locator("#namehint").is_visible()
        check((vis and expect in pg.locator("#namehint").inner_text()) if expect else not vis, "nudge for: " + txt)
    pg.evaluate("localStorage.clear()")
    pg.goto(URL + "#home"); pg.goto(URL + "#capture")
    pg.fill("#q", "What would make this easier for you, Priya?"); pg.click("button[type=submit]")
    pg.screenshot(path=f"{OUT}/2-capture-nudge.png", full_page=True)
    pg.fill("#q", "What would make this easier for you?")
    pg.click("text=Clarified")
    pg.fill("#act", "share the roadmap draft")
    pg.click("button[type=submit]")
    pg.wait_for_selector("text=Better leaders")
    check(pg.locator("h1").inner_text().startswith("Better leaders"), "saved, back home")

    # second and third question; empty text blocked
    for q, who in [("What's one thing I could stop doing?", "I was asked"), ("Where are you stuck right now?", None)]:
        pg.click("text=After a meeting: note a question")
        if who: pg.click(f"text={who}")
        pg.fill("#q", q); pg.click("button[type=submit]")
        pg.wait_for_selector("text=Better leaders")
    pg.click("text=After a meeting: note a question")
    pg.click("button[type=submit]")
    check("Write the question first" in pg.locator(".status").inner_text(), "empty question blocked")
    pg.goto(URL + "#home")
    check(pg.locator(".list li").count() == 3, "three questions this week")
    check("3 questions waiting" in pg.content(), "review shows 3 waiting")
    pg.screenshot(path=f"{OUT}/3-home-week.png", full_page=True)

    # review
    pg.click("text=Start the review")
    pg.locator("input[name=rewrite]").nth(1).check()
    pg.fill("#why", "They talked for ten minutes.")
    pg.click("text=Save the review")
    check("Write a better version" in pg.locator(".status").inner_text(), "review needs a better version")
    pg.fill("#better", "What's one thing I do that gets in your way?")
    check(pg.input_value("#try") == "What's one thing I do that gets in your way?", "try-next mirrors better version")
    pg.screenshot(path=f"{OUT}/4-review.png", full_page=True)
    pg.click("text=Save the review")
    pg.wait_for_selector("text=Try in this week")
    check("Try in this week" in pg.content() and "gets in your way" in pg.content(), "home shows question to try")
    check("Nothing waiting" in pg.content(), "nothing waiting after review")
    pg.screenshot(path=f"{OUT}/5-home-after-review.png", full_page=True)

    # library + action done
    pg.click("nav >> text=Library")
    check(pg.locator("text=Better:").count() == 1, "library shows better version")
    pg.locator("input[type=checkbox]").first.check()
    pg.goto(URL + "#library")
    check(pg.locator("input[type=checkbox]").first.is_checked(), "action done persists")
    pg.screenshot(path=f"{OUT}/6-library.png", full_page=True)

    # export, delete, restore
    pg.goto(URL + "#data")
    with pg.expect_download() as dl:
        pg.click("text=Save a copy")
    path = dl.value.path()
    data = json.load(open(path))
    check(len(data["questions"]) == 3 and len(data["reviews"]) == 1, "export has data")
    pg.click("text=Delete everything")
    pg.click("text=Yes, delete everything")
    check("No questions yet this week" in pg.content(), "delete all works")
    pg.goto(URL + "#data")
    pg.set_input_files("#restore", path)
    pg.wait_for_selector("text=Replace with the copy")
    check("with 3 from the copy" in pg.content(), "restore asks before replacing")
    pg.click("text=Replace with the copy")
    pg.wait_for_timeout(200)
    check("Restored 3 questions" in pg.locator(".status").inner_text(), "restore works")
    # a damaged copy must never leave a blank screen
    nasty = os.path.join(OUT, "nasty.json")
    json.dump({"v": 1, "questions": [{"text": "Ok?", "at": "2026-12-01T10:00:00Z", "better": {"x": 1}, "where": "constructor", "landed": "__proto__"}, {"text": 5}], "actions": [], "reviews": [], "tryNext": {"a": 1}}, open(nasty, "w"))
    pg.set_input_files("#restore", nasty); pg.wait_for_selector("text=Replace with the copy"); pg.click("text=Replace with the copy"); pg.wait_for_timeout(200)
    check("1 damaged entries were left out" in pg.locator(".status").inner_text(), "damaged entries reported")
    pg.goto(URL + "#library")
    check(pg.locator("h1").inner_text() == "Library" and "Ok?" in pg.content() and "function" not in pg.locator("main").inner_text(), "damaged copy still renders safely")
    pg.evaluate("localStorage.setItem('afterthis.v1', '{broken')")
    pg.goto(URL + "#home"); pg.reload()
    check(pg.locator("h1").count() == 1, "corrupt storage still renders")
    check(pg.evaluate("localStorage.getItem('afterthis.v1.corrupt')") == "{broken", "corrupt data kept aside")
    pg.goto(URL + "#data")
    check(pg.evaluate("document.getElementById('restore').tabIndex") == -1, "file input not a tab stop")
    pg.set_input_files("#restore", path); pg.wait_for_selector("text=Replace with the copy"); pg.click("text=Replace with the copy"); pg.wait_for_timeout(200)
    bad = os.path.join(OUT, "bad.json"); open(bad, "w").write('{"v":2}')
    pg.set_input_files("#restore", bad); pg.wait_for_timeout(300)
    check("not an afterthis copy" in pg.locator(".status").inner_text(), "bad file rejected")
    # injected markup is shown as text
    pg.goto(URL + "#capture")
    pg.fill("#q", "<img src=x onerror=alert(1)> what now?")
    pg.click("button[type=submit]")
    pg.wait_for_selector("text=Better leaders")
    check(pg.locator("img").count() == 0 and "&lt;img" in pg.content(), "markup shown as text")
    pg.screenshot(path=f"{OUT}/7-data.png", full_page=True)
    # keyboard: tab reaches primary button
    pg.goto(URL + "#home"); pg.keyboard.press("Tab"); pg.keyboard.press("Tab")
    check(pg.evaluate("document.activeElement.tagName") in ("A", "BUTTON"), "keyboard focus moves to controls")
    check(not [e for e in errs if "Content Security Policy" in e or "Uncaught" in e], "no CSP or script errors: " + "; ".join(errs[:3]))
    b.close()
print("\n%d failures" % len(fails)); sys.exit(1 if fails else 0)
