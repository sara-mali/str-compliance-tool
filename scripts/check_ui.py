"""Optional browser regression checks with intercepted Flask responses only.

Requires Playwright + installed Chromium. No live server or Census requests.
Run: .venv/bin/python scripts/check_ui.py [--screenshots /tmp/str-compass-ui]
"""

import argparse
from pathlib import Path
import sys
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import create_app
from tests.test_boston_audit import boston_form
from tests.test_san_francisco_audit import sf_form
from tests.test_municipal_profiles import city_form
from tests.test_princeton import princeton_form
from tests.test_philadelphia import phl_form
from tests.test_washington import dc_form
from tests.test_austin import austin_form

ORIGIN = "http://str-compass.test"


def fake_photon(req, timeout):
    """Fictional Photon results so browser checks never contact OpenStreetMap."""
    from io import BytesIO
    import json
    rows = [("10", "Fictional Lane", "Princeton", "New Jersey", "08540"),
            ("20", "Fictional Lane", "Philadelphia", "Pennsylvania", "19103"),
            ("30", "Fictional Lane", "Trenton", "New Jersey", "08608")]
    features = [{"properties": {"countrycode": "US", "housenumber": n, "street": st, "city": c, "state": state, "postcode": z}}
                for n, st, c, state, z in rows]
    return BytesIO(json.dumps({"features": features}).encode())


def run(screenshots=None):
    from playwright.sync_api import sync_playwright
    app = create_app({"TESTING": True, "ADDRESS_SUGGEST_OPENER": fake_photon, "MAPBOX_ACCESS_TOKEN": None})
    client = app.test_client()
    checks = []
    errors = []

    def serve(route):
        req = route.request
        url = urlsplit(req.url)
        if url.netloc != "str-compass.test":
            raise AssertionError("Unexpected external browser request")
        # Never invoke a real geocoder during browser validation.
        assert url.path != "/locate", "Address lookups belong in mocked API tests"
        response = client.open(url.path, method=req.method, data=dict(parse_qsl(req.post_data or "", keep_blank_values=True)))
        route.fulfill(status=response.status_code, headers=dict(response.headers), body=response.data)

    def open_page(browser, javascript=True, width=1280, scheme="light"):
        context = browser.new_context(java_script_enabled=javascript, viewport={"width": width, "height": 900}, color_scheme=scheme)
        context.route("**/*", serve)
        page = context.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(ORIGIN + "/check")
        return context, page

    def fill(page, form):
        # Two passes: answering one question can reveal another that depends on it.
        for name, value in list(form.items()) * 2:
            control = page.locator(f'[name="{name}"]')
            if not control.count() or not control.is_visible():
                continue
            if control.evaluate("el => el.tagName") == "SELECT":
                control.select_option(value)
            else:
                control.fill(value)

    def choose_city(page, form, javascript=True):
        page.locator("#municipality").fill(form["municipality"])
        page.locator("#state").fill(form["state"])
        if not javascript:
            page.get_by_role("button", name="Update city questions").click()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context, page = open_page(browser)
        page.keyboard.press("Tab")
        assert page.locator(".skip-link").evaluate("el => el === document.activeElement")
        assert page.locator(".skip-link").evaluate("el => parseFloat(getComputedStyle(el).outlineWidth) >= 3")
        assert page.locator(".form-step:visible").count() == 1
        assert page.locator("#address").is_visible()
        assert page.locator("#form-progress").inner_text().startswith("Step 1 of 4")
        choose_city(page, {"municipality": "Brooklyn", "state": "New York"})
        page.get_by_role("button", name="Continue", exact=True).click()
        assert page.locator("#permanent_occupant").is_visible()
        assert page.locator("#boston_category").is_disabled()
        page.get_by_role("button", name="Back", exact=True).click()
        choose_city(page, boston_form())
        page.get_by_role("button", name="Skip to all questions").click()
        assert page.locator(".form-step:visible").count() == 4
        assert page.locator("#boston_category").is_visible()
        assert page.locator("#permanent_occupant").is_disabled()
        assert page.locator("#unhosted_nights").is_disabled()
        # Conditional questions: Boston guest and residence questions follow the category.
        page.locator("#boston_category").select_option("")
        assert page.locator("#guest_count").is_hidden() and page.locator("#primary_residence").is_hidden()
        page.locator("#boston_category").select_option("limited_share")
        assert page.locator("#guest_count").is_visible() and page.locator("#primary_residence").is_visible()
        page.locator("#guest_count").fill("4")
        page.locator("#boston_category").select_option("owner_adjacent")
        assert page.locator("#guest_count").is_hidden() and page.locator("#guest_count").is_disabled()
        assert page.locator("#host_present").is_visible()
        assert page.locator("input[type=checkbox][name$=_unknown]").count() == 0
        fields = page.locator("#questionnaire").evaluate("form => Object.fromEntries(new FormData(form))")
        assert "guest_count" not in fields and "primary_residence" not in fields
        assert "address" not in fields and "permanent_occupant" not in fields
        page.locator("#boston_category").select_option("limited_share")
        page.get_by_role("button", name="Use step-by-step questions").click()
        for _ in range(3):
            page.get_by_role("button", name="Continue", exact=True).click()
        assert page.locator("#form-progress").inner_text().startswith("Step 4 of 4")
        assert page.locator("#assess-submit").is_visible()
        checks.append("JS navigation, all-questions escape, aliases, Back/city changes and conditional questions")
        context.close()

        # Type-ahead: landing page pick posts only city/state and skips to The property.
        context, page = open_page(browser)
        page.goto(ORIGIN)
        page.locator("#address").fill("Fictional Lane")
        page.locator("#address-suggestions li").first.wait_for()
        assert page.locator("#address").get_attribute("aria-expanded") == "true"
        assert page.locator("#address-suggestions li").count() == 3
        if screenshots:
            screenshots.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(screenshots / "suggestions-1280-light.png"))
        page.locator("#address-suggestions li", has_text="Princeton").click()
        page.wait_for_url(ORIGIN + "/check")
        assert page.locator("#municipality").input_value() == "Princeton"
        assert page.locator('.form-step[data-step="1"]').is_visible()
        assert page.locator("#princeton_arrangement").is_visible()
        assert "City found" in page.locator("#location-message").inner_text()
        # In-page pick with the keyboard switches city questions without a reload.
        page.get_by_role("button", name="Back").click()
        page.locator("#address").fill("Fictional Lane")
        page.locator("#address-suggestions li").first.wait_for()
        page.keyboard.press("ArrowDown")
        page.keyboard.press("ArrowDown")
        page.keyboard.press("Enter")
        assert page.locator("#municipality").input_value() == "Philadelphia"
        assert page.locator('.form-step[data-step="1"]').is_visible()
        page.get_by_role("button", name="Continue").click()
        assert page.locator("#phl_use_category").is_visible()
        # Unsupported city stays on Where with a clear message.
        page.get_by_role("button", name="Back").click()
        page.get_by_role("button", name="Back").click()
        page.locator("#address").fill("Fictional Lane")
        page.locator("#address-suggestions li", has_text="Trenton").click()
        assert page.locator('.form-step[data-step="0"]').is_visible()
        assert "not yet supported" in page.locator("#location-message").inner_text()
        page.locator("#address").fill("Fictional Lane")
        page.locator("#address-suggestions li").first.wait_for()
        page.keyboard.press("Escape")
        assert page.locator("#address-panel").is_hidden()
        assert context.cookies() == []
        checks.append("Address suggestions: landing pick, keyboard pick, unsupported city, Escape")
        context.close()

        forms = [boston_form(), sf_form(), city_form("NYC", "NY", permanent_occupant="yes", counted_guests="2"),
                 princeton_form(), phl_form(), dc_form(), austin_form()]
        for javascript in (True, False):
            for form in forms:
                context, page = open_page(browser, javascript=javascript)
                choose_city(page, form, javascript)
                if javascript:
                    page.get_by_role("button", name="Skip to all questions").click()
                else:
                    assert page.locator(".form-step:visible").count() == 4
                fill(page, form)
                assert page.locator("input:visible, select:visible").evaluate_all("els => els.every(el => el.labels.length > 0)")
                page.locator("#assess-submit").click()
                assert page.locator("[data-status]").get_attribute("data-status") == "eligible_pending_requirements"
                assert page.locator("details[open]").count() == 0
                before = page.locator("[data-status]").inner_text()
                page.locator('.action-heading input').first.check()
                assert page.locator("[data-status]").inner_text() == before
                assert context.cookies() == []
                if javascript:
                    assert page.evaluate("localStorage.length + sessionStorage.length") == 0
                page.get_by_role("link", name="Full requirement and scope").first.click()
                assert page.locator(".result-details details[open]").count() == 1
                page.get_by_text("Your answers", exact=True).click()
                page.get_by_role("button", name="Edit answers").click()
                if javascript:
                    page.get_by_role("button", name="Skip to all questions").click()
                assert page.locator("#permit_status").input_value() == "valid"
                assert page.locator("#stay_length").input_value() == "3"
                assert page.locator("#address").input_value() == ""
                mode = "JS" if javascript else "no-JS"
                checks.append(f'{form["municipality"]}: {mode} native submit, temporary checklist and edit round trip')
                context.close()

        if screenshots:
            screenshots.mkdir(parents=True, exist_ok=True)
            for width in (375, 768, 1280):
                for scheme in ("light", "dark"):
                    context, page = open_page(browser, width=width, scheme=scheme)
                    for kind in ("home", "questionnaire", "results"):
                        if kind == "home":
                            page.goto(ORIGIN)
                        elif kind == "questionnaire":
                            page.goto(ORIGIN + "/check")
                            choose_city(page, boston_form())
                        else:
                            page.get_by_role("button", name="Skip to all questions").click()
                            fill(page, boston_form())
                            page.locator("#assess-submit").click()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, scheme, kind)
                        if kind == "home":
                            clipped = page.evaluate("""() => [...document.querySelectorAll('.city-list li')].filter(li => {
                                const box = li.getBoundingClientRect();
                                return [...li.querySelectorAll('*')].some(c => c.getBoundingClientRect().right > box.right - 2)
                                    || li.scrollWidth > li.clientWidth + 1; }).map(li => li.innerText)""")
                            assert not clipped, (width, clipped)
                        if kind == "results":
                            page.get_by_text("Full rule-by-rule assessment", exact=True).click()
                            overflowing = ("[...document.querySelectorAll('body *')]"
                                           ".filter(el => el.getBoundingClientRect().right > innerWidth)"
                                           ".map(el => [el.tagName, el.className, el.getBoundingClientRect().width])")
                            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.evaluate(overflowing)
                            page.get_by_text("Full rule-by-rule assessment", exact=True).click()
                        page.screenshot(path=str(screenshots / f"{kind}-{width}-{scheme}.png"), full_page=True)
                    checks.append(f"{width}px {scheme}: home, questionnaire and results without page overflow")
                    for form in (princeton_form(), phl_form(), dc_form(), austin_form()):
                        page.goto(ORIGIN + "/check")
                        choose_city(page, form)
                        page.get_by_role("button", name="Skip to all questions").click()
                        fill(page, form)
                        page.locator("#assess-submit").click()
                        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (width, scheme, form["municipality"])
                        city = form["municipality"].lower()
                        page.screenshot(path=str(screenshots / f"results-{city}-{width}-{scheme}.png"), full_page=True)
                    context.close()
        browser.close()
    assert not errors, errors
    print("\n".join("PASS " + check for check in checks))
    print(f"{len(checks)} browser scenarios passed; no JavaScript errors or external requests.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screenshots", type=Path)
    run(parser.parse_args().screenshots)
