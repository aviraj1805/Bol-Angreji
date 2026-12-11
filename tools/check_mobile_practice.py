"""Local-only mobile acceptance checks. Never connects to the hosted database."""
import os,sys,tempfile,sqlite3,threading,logging,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from werkzeug.security import generate_password_hash

def main():
    with tempfile.TemporaryDirectory() as folder:
        os.environ['BOL_DATA_DIR']=folder
        from app import create_app
        from practice_engine import BOOK
        app=create_app({'TESTING':True,'DATABASE':str(Path(folder)/'test.db')})
        with sqlite3.connect(app.config['DATABASE']) as db:
            db.execute('INSERT INTO users VALUES(1,?,?,?,?,?,?)',('mobile@example.invalid',generate_password_hash('mobile-test-only'),'Mobile check','MOBILE','english',0))
            db.execute('INSERT INTO beta_members VALUES(1)')
        db.close()
        logging.getLogger('werkzeug').setLevel(logging.ERROR)
        server=make_server('127.0.0.1',5058,app)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        out=Path('audit/mobile');out.mkdir(exist_ok=True)
        try:
            with sync_playwright() as pw:
                browser=pw.chromium.launch(headless=True,channel='chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
                page=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto('http://127.0.0.1:5058/account')
                page.locator('[name=email]').fill('mobile@example.invalid');page.locator('[name=password]').fill('mobile-test-only');page.locator('form.panel button').click()
                checked=[]
                for i,t in enumerate(BOOK):
                    page.goto(f'http://127.0.0.1:5058/lesson/{i}')
                    page.get_by_role('button',name='Try it',exact=True).click()
                    assert page.locator('h1').inner_text()==t['title']
                    for si in range(len(t['sections'])):
                        page.goto(f'http://127.0.0.1:5058/lesson/{i}?section={si}')
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(i,si,'overflow')
                        assert page.locator('form [name=qid]').count()==len(t['sections'][si]['questions'])
                    checked.append(t['title'])
                # Voice is tested before deliberately disabling the microphone.
                page.goto('http://127.0.0.1:5058/lesson/0?section=6')
                voice_card=page.locator('.question-card').first
                voice_id=voice_card.get_attribute('id')
                uploads=[]
                page.on('request',lambda req:uploads.append(req) if req.method=='POST' and ('audio/' in req.headers.get('content-type','') or 'multipart/' in req.headers.get('content-type','')) else None)
                voice_card.get_by_role('button',name='Record my reply',exact=True).click()
                page.wait_for_timeout(1400)
                voice_card.get_by_role('button',name='Stop recording',exact=True).click()
                player=voice_card.locator('.voice audio')
                player.wait_for(state='visible')
                assert voice_card.locator('button[type=submit]').is_disabled()
                assert player.evaluate('a => a.playbackRate')==1
                player.evaluate('a => {a.muted=true; return a.play()}')
                page.wait_for_function('(id) => !document.querySelector("#"+id+" button[type=submit]").disabled',arg=voice_id)
                assert voice_card.locator('input[name=reviewed]:enabled').count()==1
                voice_card.locator('.self-check input').check()
                voice_card.get_by_role('button',name='Save as self-assessed',exact=True).click()
                assert 'Saved as self-assessed' in voice_card.inner_text()
                assert not uploads
                with sqlite3.connect(app.config['DATABASE']) as con:
                    assert con.execute('SELECT answer FROM question_progress WHERE qid=?',(voice_id,)).fetchone()[0]=='[Private spoken response; self-reviewed]'
                con.close()
                page.screenshot(path=str(out/'private-voice-mobile.png'),full_page=True)
                page.goto('http://127.0.0.1:5058/lesson/0?section=1')
                card=page.locator('#T01-S02-I002');card.locator('[value=decide]').check();card.get_by_role('button',name='Check answer').click()
                assert 'Try again.' in card.inner_text()
                card.locator('[value=decision]').check();card.get_by_role('button',name='Retry answer').click()
                assert 'Correct.' in card.inner_text()
                page.screenshot(path=str(out/'noun-mobile.png'),full_page=True)
                page.screenshot(path=str(out/'question-mobile-viewport.png'))
                page.goto('http://127.0.0.1:5058/lesson/1?section=2');page.screenshot(path=str(out/'matching-mobile.png'),full_page=True)
                page.add_init_script("Object.defineProperty(navigator,'mediaDevices',{value:undefined})")
                page.goto('http://127.0.0.1:5058/lesson/0?section=6')
                assert page.get_by_text('Recording is unavailable here.',exact=False).count()>0
                assert page.locator('textarea').first.is_visible()
                for si,section in enumerate(BOOK[0]['sections']):
                    page.goto(f'http://127.0.0.1:5058/lesson/0?section={si}')
                    for q in section['questions']:
                        card=page.locator('#'+q['id'])
                        answer=(q['answers'] or q['options'] or ['My original response follows the instruction and I have reviewed it.'])[0]
                        if q['options']:
                            if q['kind']=='matching':card.locator('select').select_option(label=answer)
                            else:card.locator('input[type=radio]').filter(has=None).first.check() if not q['answers'] else card.locator(f'input[type=radio][value="{answer}"]').check()
                        else:card.locator('textarea').fill(answer)
                        if q['key_status']=='self_review':card.locator('.self-check input').check()
                        card.locator('button[type=submit]').click()
                    assert 'Section complete' in page.locator('main').inner_text()
                assert 'Chapter complete' in page.locator('main').inner_text()
                page.screenshot(path=str(out/'noun-complete-mobile.png'),full_page=True)
                page.get_by_role('button',name='Sign out',exact=True).click()
                page.goto('http://127.0.0.1:5058/account')
                page.locator('[name=email]').fill('mobile@example.invalid');page.locator('[name=password]').fill('mobile-test-only');page.locator('form.panel button').click()
                page.goto('http://127.0.0.1:5058/lesson/0')
                assert 'Chapter complete' in page.locator('main').inner_text()
                # A longer chapter uses per-question checking throughout and
                # retains every section after signing in again.
                for si,section in enumerate(BOOK[7]['sections']):
                    page.goto(f'http://127.0.0.1:5058/lesson/7?section={si}')
                    for q in section['questions']:
                        card=page.locator('#'+q['id'])
                        answer=(q['answers'] or q['options'] or ['My sentence uses every supplied word in a clear order.'])[0]
                        if q['options']:card.locator('input[type=radio]').filter(has=None).first.check() if not q['answers'] else card.locator(f'input[type=radio][value="{answer}"]').check()
                        else:card.locator('textarea').fill(answer)
                        if q['key_status']=='self_review':card.locator('.self-check input').check()
                        card.locator('button[type=submit]').click()
                    assert 'Section complete' in page.locator('main').inner_text()
                assert 'Chapter complete' in page.locator('main').inner_text()
                page.screenshot(path=str(out/'long-lesson-complete-mobile.png'),full_page=True)
                page.get_by_role('button',name='Sign out',exact=True).click()
                page.goto('http://127.0.0.1:5058/account')
                page.locator('[name=email]').fill('mobile@example.invalid');page.locator('[name=password]').fill('mobile-test-only');page.locator('form.panel button').click()
                page.goto('http://127.0.0.1:5058/lesson/7')
                assert 'Chapter complete' in page.locator('main').inner_text()
                assert not errors,errors
                (out/'results.json').write_text(json.dumps({'viewport':'390x844','chapters':checked,'all_sections_checked':True,'wrong_answer_retry':True,'simulated_microphone_record_replay_self_review':True,'audio_uploads':len(uploads),'microphone_fallback':True,'noun_completed_and_resumed_after_signout':True,'simple_present_114_responses_completed_and_resumed_after_signout':True,'page_errors':errors},indent=2))
                browser.close()
                print('PASS: all 24 chapters / all sections, mobile overflow and controls, wrong/correct retry, microphone fallback; zero JS errors')
        finally:server.shutdown();thread.join()

if __name__=='__main__':main()
