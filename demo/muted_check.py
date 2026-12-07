"""Capture phone views and exercise both lesson paths with Chrome audio muted."""
import logging
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server
from phone_check import ROOT, create_app


def run(stage, folder):
    database=folder/'students.db'
    app=create_app(dict(PRIVATE_BETA=False,DATABASE=str(database)))
    with sqlite3.connect(database) as db:
        for path in ('english','interview'):
            uid=db.execute("INSERT INTO users(name,email,password,path,start,code) VALUES(?,?,?,?,?,?)",
                (path,path+'@example.org',generate_password_hash('phone-check'),path,0,path)).lastrowid
            db.execute("INSERT INTO orders(uid,price,commission,status) VALUES(?,600,0,'paid')",(uid,))
    db.close()
    server=make_server('127.0.0.1',0,app)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    shots=ROOT/'demo/screens'
    shots.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',args=['--mute-audio'])
        try:
            for path,lesson in [('english',0),('interview',25)]:
                page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
                page.route('https://fonts.googleapis.com/**',lambda route:route.abort())
                page.goto(base+'/account')
                page.locator('[name=email]').fill(path+'@example.org')
                page.locator('[name=password]').fill('phone-check')
                page.locator('form button').last.click()
                page.goto(base+f'/lesson/{lesson}')
                page.screenshot(path=shots/f'{path}-{stage}.png')
                if stage=='after':
                    assert page.locator('.speed').input_value()=='1.15'
                    assert page.locator('.teacher-talk audio').evaluate('a=>a.playbackRate')==1.15
                    for speed in ('1','1.15','1.3'):
                        with page.expect_response(lambda r:r.url.endswith('/narration-speed')) as saved:
                            page.locator('.speed').select_option(speed)
                        assert saved.value.status==204
                        assert page.locator('.teacher-talk audio').evaluate('a=>a.playbackRate')==float(speed)
                    page.get_by_role('button',name='Try it').click()
                    if path=='english':
                        page.locator('[value=labelled]').check()
                        page.locator('button[type=submit]').last.click()
                        assert page.locator('[role=alert]').is_visible()
                        page.locator('[value=sensor]').check()
                        page.locator('button[type=submit]').last.click()
                        assert page.locator('[role=status]').first.is_visible()
                    replies=['I use a ruler and the fitter uses a gauge.'] if path=='english' else [
                        'Students lost time waiting for kits. I labelled the shelves and queues shortened.',
                        'I counted six fewer requests for help after the labels went up.']
                    for reply in replies:
                        page.get_by_role('button',name='Type instead',exact=True).click()
                        assert page.locator('.private-recorder audio').evaluate('a=>a.playbackRate')==1
                        page.locator('textarea').fill(reply)
                        page.locator('button[type=submit]').last.click()
                    assert page.get_by_text('Progress saved.',exact=True).is_visible()
                    page.reload()
                    assert page.get_by_text('Progress saved.',exact=True).is_visible()
                    page.goto(base+f'/lesson/{lesson+1}')
                    assert page.locator('.teacher-talk audio').evaluate('a=>a.playbackRate')==1.3
                    assert page.locator('.speed').input_value()=='1.3'
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.close()
        finally:
            browser.close()
            server.shutdown()

if __name__=='__main__':
    logging.getLogger('werkzeug').setLevel(logging.ERROR)
    with tempfile.TemporaryDirectory() as folder:
        run(sys.argv[1],Path(folder))
