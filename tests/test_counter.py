import os
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

PAGE = (Path(__file__).parents[1] / "index.html").as_uri()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"))
        yield b
        b.close()


@pytest.fixture
def page(browser):
    ctx = browser.new_context(viewport={"width": 375, "height": 700})
    pg = ctx.new_page()
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(PAGE, wait_until="domcontentloaded")
    yield pg
    ctx.close()
    assert errors == []


def life(page, seat):
    return int(page.locator(".num").nth(seat).inner_text())


def status(page, seat):
    return page.locator(".why").nth(seat).inner_text()


def tap(page, seat, side, times=1):
    half = page.locator(".seat").nth(seat).locator(".half").nth(side)
    for _ in range(times):
        half.click(position={"x": 20, "y": 20})


def damage(page, seat, row, times):
    page.locator(".dmg").nth(seat).click()
    add = page.locator("#drows .row").nth(row).locator("button").nth(1)
    for _ in range(times):
        add.click()
    page.locator("#dsheet .done").click()


def test_taps_change_life_and_undo_as_one_step(page):
    assert life(page, 0) == 40
    tap(page, 0, 0, times=3)
    assert life(page, 0) == 37
    page.click("#undo")
    assert life(page, 0) == 40


def test_hold_changes_life_by_ten(page):
    box = page.locator(".seat").nth(1).locator(".half").nth(1).bounding_box()
    page.mouse.move(box["x"] + 15, box["y"] + 15)
    page.mouse.down()
    page.wait_for_timeout(600)
    page.mouse.up()
    assert life(page, 1) == 50


def test_commander_damage_is_lethal_at_21(page):
    damage(page, 2, row=0, times=20)
    assert (life(page, 2), status(page, 2)) == (20, "")
    damage(page, 2, row=0, times=1)
    assert (life(page, 2), status(page, 2)) == (19, "Out: commander damage")


def test_21_split_across_two_commanders_is_not_lethal(page):
    damage(page, 2, row=0, times=11)
    damage(page, 2, row=1, times=10)
    assert (life(page, 2), status(page, 2)) == (19, "")


def test_poison_is_lethal_at_10_and_leaves_life_alone(page):
    damage(page, 3, row=3, times=9)
    assert status(page, 3) == ""
    damage(page, 3, row=3, times=1)
    assert (life(page, 3), status(page, 3)) == (40, "Out: poison")


def test_zero_life_is_out(page):
    tap(page, 0, 0, times=40)
    assert (life(page, 0), status(page, 0)) == (0, "Out: no life left")


def test_reload_keeps_game_and_new_game_can_be_undone(page):
    tap(page, 0, 0, times=5)
    page.reload(wait_until="domcontentloaded")
    assert life(page, 0) == 35
    page.click("#new")
    assert life(page, 0) == 40
    page.click("#undo")
    assert life(page, 0) == 35


@pytest.mark.parametrize("count", [2, 3, 4, 5, 6])
def test_player_count(page, count):
    page.click("#set")
    page.locator("#pn button", has_text=str(count)).click()
    page.locator("#ssheet .done").click()
    assert page.locator(".seat").count() == count


def test_screen_stays_awake(page):
    # Fake wake lock: the first request is refused, as on low battery
    page.add_init_script("""
        window.locks = []; window.asked = 0;
        Object.defineProperty(navigator, 'wakeLock', {value: {request: async () => {
            if (!window.asked++) throw new Error('refused');
            const lock = {released: false}; window.locks.push(lock); return lock;
        }}});
    """)
    page.reload(wait_until="domcontentloaded")
    assert page.evaluate("[asked, locks.length]") == [1, 0]
    tap(page, 0, 0, times=2)
    assert page.evaluate("[asked, locks.length]") == [2, 1]
    # The browser drops the lock when the page is hidden
    page.evaluate("locks[0].released = true; document.dispatchEvent(new Event('visibilitychange'))")
    assert page.evaluate("[asked, locks.length]") == [3, 2]


def test_ios_also_plays_a_silent_video(page):
    # WebKit only keeps the screen on for a playing video that is unmuted and not looping
    tap(page, 0, 0)
    assert page.locator("#awake").count() == 0
    page.add_init_script("""
        window.plays = 0; window.stopped = true;
        Object.defineProperty(navigator, 'standalone', {value: true});
        Object.defineProperty(HTMLMediaElement.prototype, 'paused', {get: () => stopped});
        HTMLMediaElement.prototype.play = async () => { plays++; stopped = false; };
    """)
    page.reload(wait_until="domcontentloaded")
    tap(page, 0, 0, times=2)
    assert page.evaluate("plays") == 1
    assert page.evaluate("[awake.muted, awake.loop, awake.playsInline]") == [False, False, True]
    # iOS pauses it in the background
    page.evaluate("stopped = true; document.dispatchEvent(new Event('visibilitychange'))")
    assert page.evaluate("plays") == 2
