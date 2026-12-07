"""Phone-sized HTTPS release rehearsal, each installation in a fresh code directory."""
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen
import ssl

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from deploy.package import package
from deploy.manage_beta import manage

WORKER="""
from pathlib import Path
import runpy, os, sys
from werkzeug.serving import make_server
root=Path(os.environ['BOL_HOST_DIR'])
app=runpy.run_path(str(root/'wsgi.py'))['application']
server=make_server('127.0.0.1',int(sys.argv[1]),app,ssl_context='adhoc',threaded=True)
(root/'port').write_text(str(server.server_port))
server.serve_forever()
"""

def install_and_start(bundle,root,port=0):
    env=dict(os.environ,BOL_HOST_DIR=str(root))
    subprocess.run([sys.executable,str(bundle)],env=env,check=True,stdout=subprocess.DEVNULL)
    marker=root/'port'
    marker.unlink(missing_ok=True)
    process=subprocess.Popen([sys.executable,'-c',WORKER,str(port)],env=env,cwd=root,stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            if process.poll() is not None:
                raise RuntimeError("Release worker exited")
            if marker.exists() and marker.read_text():
                port=int(marker.read_text())
                urlopen(f'https://127.0.0.1:{port}/',context=ssl._create_unverified_context(),timeout=5).close()
                return process,port
            time.sleep(.1)
        raise TimeoutError("Release worker did not start")
    except BaseException:
        process.terminate()
        process.wait()
        raise

def check(root,browser):
    bundle=package(root/'beta.zip')
    host=root/'persistent-host'
    worker,port=install_and_start(bundle,host)
    origin=f'https://127.0.0.1:{port}'
    invite=manage(host/'data','issue',origin)
    secret=secrets.token_urlsafe(18)
    def phone():
        ctx=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,ignore_https_errors=True)
        ctx.route('https://fonts.googleapis.com/**',lambda route:route.abort())
        return ctx.new_page()
    def register(page,email):
        page.goto(invite)
        page.get_by_role('button',name='Use invite').click()
        page.locator('[name=name]').fill('Beta learner')
        page.locator('[name=email]').fill(email)
        page.locator('[name=password]').fill(secret)
        page.get_by_role('button',name='Create account').click()
        page.locator('button[value=interview]').click()
        for values in [('intro','question'),('time','place'),('correct',),('goal','action','result')]:
            for value in values:
                page.locator(f'input[value="{value}"]:not([type=hidden])').check()
            page.locator('button[type=submit]').click()
    try:
        page=phone()
        page.goto(origin)
        assert invite.split('#')[1] not in page.content() and not page.locator('a[href*="/invite"]').count()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.locator('[data-answer=general]').click()
        assert 'Try again' in page.locator('.demo-feedback').inner_text()
        page.locator('[data-answer=specific]').click()
        assert 'Yes.' in page.locator('.demo-feedback').inner_text()
        page.locator('.demo-sheet audio').evaluate('a=>a.play()')
        page.wait_for_function("document.querySelector('.demo-sheet audio').currentTime>0.05")
        assert page.goto(origin+'/account?mode=register').status==403
        register(page,'friend@example.org')
        page.goto(origin+'/lesson/0')
        page.get_by_role('button',name='Try it').click()
        page.locator('[value=sensor]').check()
        page.get_by_role('button',name='Check answer').click()
        page.get_by_role('button',name='Type instead').click()
        page.locator('textarea').fill('The technician uses the ruler and the fitter uses the gauge.')
        page.get_by_role('button',name='Save reply').click()
        assert page.get_by_text('Progress saved.',exact=True).is_visible()
        assert page.goto(origin+'/lesson/52').status==200
        page.goto(origin+'/path')
        page.locator('button[value=english]').click()
        assert page.goto(origin+'/lesson/52').status==403
        page.goto(origin+'/path')
        page.locator('button[value=interview]').click()
        assert page.goto(origin+'/lesson/52').status==200
        second=phone()
        register(second,'second@example.org')
        assert b'0 of 53 topic lessons completed' in second.goto(origin+'/studio').body()
        second.context.close()
        page.get_by_role('button',name='Sign out').click()
        release=(host/'active-release').read_text()
        worker.terminate()
        worker.wait()
        worker,port=install_and_start(bundle,host,port)
        assert release!=(host/'active-release').read_text()
        page.goto(origin+'/account')
        page.locator('[name=email]').fill('friend@example.org')
        page.locator('[name=password]').fill(secret)
        page.locator('form button').last.click()
        assert '1 of 53 topic lessons completed' in page.locator('main').inner_text()
        page.goto(origin+'/lesson/0')
        assert page.get_by_text('Progress saved.',exact=True).is_visible()
        csrf=page.locator('[name=csrf]').first.input_value()
        for endpoint in ('checkout','refund/1','payout'):
            assert page.request.post(origin+'/'+endpoint,form={'csrf':csrf}).status==404
        pending=phone()
        pending.goto(invite)
        pending.get_by_role('button',name='Use invite').click()
        manage(host/'data','disable')
        assert pending.reload().status==403
        pending.goto(invite)
        pending.get_by_role('button',name='Use invite').click()
        assert pending.get_by_role('alert').is_visible()
        assert page.goto(origin+'/lesson/0').status==200
        pending.context.close()
        page.context.close()
        print('PASS: public demo, gated signup, both paths, mock access, separate accounts, payments blocked, revocation and saved lesson after redeployment.')
    finally:
        worker.terminate()
        worker.wait()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome')
        try:
            check(Path(folder),browser)
        finally:
            browser.close()
