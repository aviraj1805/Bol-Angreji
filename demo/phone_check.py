"""Run against an isolated database. Requires Playwright, Chrome and ffmpeg on PATH."""
import logging
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import create_app


def export_movie(frames, folder, filename="campus-event-phone.mp4"):
    clips = []
    for i, (picture, duration, sound) in enumerate(frames):
        name = f'clip{i}.mp4'
        cmd = ['ffmpeg','-loglevel','error','-y','-loop','1','-framerate','10','-i',str(picture)]
        if sound:
            cmd += ['-i',str(sound)]
        else:
            cmd += ['-f','lavfi','-i','anullsrc=r=44100:cl=mono']
        subprocess.run(cmd + ['-af','apad','-t',str(duration),'-c:v','libx264','-preset','veryfast',
                              '-pix_fmt','yuv420p','-c:a','aac','-ar','44100','-ac','1',str(folder/name)],check=True)
        clips.append(f"file '{name}'")
    manifest = folder/'frames.txt'
    manifest.write_text('\n'.join(clips))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),
                    '-c','copy','-movflags','+faststart',str(ROOT/'demo'/filename)],check=True)


def run(folder, browser, base):
    page = browser.new_page(viewport=dict(width=390,height=844),is_mobile=True,
                            has_touch=True,reduced_motion='reduce')
    page.route('https://fonts.googleapis.com/**',lambda route:route.abort())
    page.add_init_script("navigator.mediaDevices.getUserMedia=async()=>{throw new DOMException('Denied','NotAllowedError')}")
    frames = []
    def capture(duration=2, sound=None):
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        path = folder/f'frame{len(frames)}.png'
        page.screenshot(path=path)
        frames.append((path,duration,sound))

    def listen(step):
        player=page.locator('.dialogue audio')
        player.evaluate('(a)=>a.play()')
        page.wait_for_function("document.querySelector('.dialogue audio').currentTime>0.1")
        player.evaluate('(a)=>{a.currentTime=0;return a.play()}')
        duration=player.evaluate('(a)=>a.duration')
        page.evaluate('scrollTo(0,0)')
        capture(duration+1,ROOT/f'static/dialogue/event-{step}.mp3')

    page.goto(base+'/account?mode=register')
    page.locator('[name=name]').fill('Aditi')
    page.locator('[name=email]').fill('aditi@example.org')
    page.locator('[name=password]').fill('sample-pass')
    page.locator('form button').last.click()
    page.locator('[value=english]').click()
    for values in [('intro','question'),('time',),('correct',),('goal','action','result')]:
        for value in values:
            page.locator(f'input[value="{value}"]:not([type=hidden])').check()
        capture()
        page.locator('form button').last.click()
    assert page.get_by_role('heading',name='Find a campus event').is_visible()
    capture(3)
    page.get_by_role('link',name='Start here').click()
    page.get_by_role('button',name='Try it').click()
    listen(0)
    page.get_by_text('Record my reply').click()
    assert 'type your reply' in page.locator('[data-status]').inner_text()
    page.locator('#reply').fill('Where should we meet?')
    page.get_by_text('Check my reply').click()
    page.locator('#reply').scroll_into_view_if_needed()
    assert page.get_by_role('alert').is_visible()
    capture(3)
    page.locator('#reply').fill('When does it start and where should we meet?')
    capture()
    page.get_by_text('Check my reply').click()
    listen(1)
    page.locator('input[name=answer]').nth(1).check()
    capture()
    page.get_by_text('Check my reply').click()
    listen(2)
    page.get_by_text('Type instead').click()
    page.locator('#reply').fill('Meet at the library entrance at 2:30 this afternoon.')
    page.get_by_text('Finish conversation').scroll_into_view_if_needed()
    capture()
    page.get_by_text('Finish conversation').click()
    assert page.get_by_text('Progress saved.',exact=True).is_visible()
    capture(4)
    page.get_by_text('Return to my studio').click()
    page.get_by_text('Sign out',exact=True).click()
    page.get_by_role('link',name='Sign in').click()
    page.locator('[name=email]').fill('aditi@example.org')
    page.locator('[name=password]').fill('sample-pass')
    page.locator('form button').last.click()
    completed=page.locator('.lessonlist a',has_text='Find a campus event')
    assert 'Completed' in completed.inner_text()
    completed.scroll_into_view_if_needed()
    capture(4)
    page.close()
    export_movie(frames,folder)


if __name__=='__main__':
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as playwright:
        folder=Path(temp)
        app=create_app(dict(PRIVATE_BETA=False,DATABASE=str(folder/'learning.db')))
        server=make_server('127.0.0.1',0,app)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=playwright.chromium.launch(channel='chrome')
        try:
            run(folder,browser,f'http://127.0.0.1:{server.server_port}')
        finally:
            browser.close()
            server.shutdown()
