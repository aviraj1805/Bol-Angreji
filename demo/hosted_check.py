"""Exercise the deployed beta with a private test account supplied at runtime."""
import os
import sys
from playwright.sync_api import sync_playwright

origin=os.environ["BOL_TEST_ORIGIN"].rstrip("/")
with sync_playwright() as pw:
    browser=pw.chromium.launch(channel="chrome")
    page=browser.new_page(viewport={"width":390,"height":844},is_mobile=True,has_touch=True)
    def visit(path):
        response=page.goto(origin+path,wait_until="domcontentloaded")
        assert response.status==200, (path.split("#")[0],response.status)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    try:
        if sys.argv[1]=="register":
            visit("/")
            assert page.get_by_role("heading",level=1).inner_text().startswith("Explain your ideas clearly")
            page.locator("[data-answer=specific]").click()
            assert "Yes." in page.locator(".demo-feedback").inner_text()
            assert not page.locator('a[href*="/invite"]').count()
            assert page.goto(origin+"/account?mode=register").status==403
            visit("/invite#"+os.environ["BOL_TEST_INVITE"])
            page.get_by_role("button",name="Use invite").click()
            page.locator("[name=name]").fill("Beta verification")
        else:
            visit("/account")
        page.locator("[name=email]").fill(os.environ["BOL_TEST_EMAIL"])
        page.locator("[name=password]").fill(os.environ["BOL_TEST_PASSWORD"])
        page.locator("form button").last.click()
        if sys.argv[1]=="register":
            page.locator("button[value=interview]").click()
            for values in [('intro','question'),('time','place'),('correct',),('goal','action','result')]:
                for value in values:
                    page.locator(f'input[value="{value}"]:not([type=hidden])').check()
                page.locator("button[type=submit]").click()
            visit("/lesson/52")
            visit("/lesson/0")
            page.get_by_role("button",name="Try it").click()
            page.locator("[value=sensor]").check()
            page.get_by_role("button",name="Check answer").click()
            page.get_by_role("button",name="Type instead").click()
            page.locator("textarea").fill("I handed the gauge to the fitter.")
            page.get_by_role("button",name="Save reply").click()
        else:
            assert "1 of 53 topic lessons completed" in page.locator("main").inner_text()
            visit("/lesson/0")
        assert page.get_by_text("Progress saved.",exact=True).is_visible()
        csrf=page.locator("[name=csrf]").first.input_value()
        assert page.request.post(origin+"/checkout",form={"csrf":csrf}).status==404
        page.get_by_role("button",name="Sign out").click()
        print("PASS hosted",sys.argv[1],"at 390 x 844")
    finally:
        browser.close()
