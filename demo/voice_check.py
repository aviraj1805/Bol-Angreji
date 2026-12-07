"""Phone-sized Chrome acceptance check with three synthetic spoken microphone inputs."""
import base64
import logging
import os
import subprocess
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from phone_check import ROOT, create_app, export_movie

LINES = ("I would like a graduate software role.", "I timed six students booking a lab bench and moved the room picker to the first screen.",
         "Who would guide me during training?")


def make_voice_inputs(folder):
    for i, line in enumerate(LINES):
        subprocess.run(["powershell", "-NoProfile", "-Command", """
            Add-Type -AssemblyName System.Speech
            $s=New-Object System.Speech.Synthesis.SpeechSynthesizer
            $s.SetOutputToWaveFile($env:VOICE_FIXTURE)
            $s.Speak($env:VOICE_LINE)
            $s.Dispose()
        """], env=dict(os.environ, VOICE_FIXTURE=str(folder/f"{i}.wav"), VOICE_LINE=line), check=True)


def check(page, base, folder):
    page.route("https://fonts.googleapis.com/**", lambda r:r.abort())
    page.route("**/fixture/*.wav", lambda r:r.fulfill(path=folder/r.request.url.split("/")[-1],content_type="audio/wav"))
    # Feed a different, audible utterance per turn through a real MediaStream
    # and the production MediaRecorder. No transcript or completion is injected.
    page.add_init_script("""navigator.mediaDevices.getUserMedia = async () => {
        const step = document.querySelector('[name=step]').value;
        const ctx = new AudioContext();
        await ctx.resume();
        const response = await fetch('/fixture/' + step + '.wav');
        const data = await ctx.decodeAudioData(await response.arrayBuffer());
        const source = ctx.createBufferSource();
        source.buffer = data;
        const output = ctx.createMediaStreamDestination();
        source.connect(output);
        window.fixturePlayed = false;
        source.onended = () => { window.fixturePlayed = true; };
        source.start(ctx.currentTime + 0.2);
        return output.stream;
    };""")
    frames=[]
    def shot(seconds=2, audio=None):
        path=folder/f"screen{len(frames)}.png"
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=path)
        frames.append((path,seconds,audio))

    page.goto(base+"/account?mode=register")
    page.locator('[name=name]').fill("Manu")
    page.locator('[name=email]').fill("manu@example.org")
    page.locator('[name=password]').fill("demo-password")
    page.locator("form button").last.click()
    page.locator("button[value=interview]").click()
    for values in [('intro','question'),('time','place'),('correct',),('goal','action','result')]:
        for value in values:
            page.locator(f'input[value="{value}"]:not([type=hidden])').check()
        page.locator('button[type=submit]').click()
    shot()
    page.get_by_role("link", name="Start here").click()
    teacher=page.locator(".teacher-talk audio")
    teacher.evaluate("a=>a.play()")
    page.wait_for_function("document.querySelector('.teacher-talk audio').currentTime>.1")
    shot(teacher.evaluate("a=>a.duration")+.3,ROOT/"static/teacher/conversation-24.mp3")
    page.get_by_role("button",name="Try it").click()
    # There are no text-entry actions during the lesson.
    for step in range(3):
        prompt=page.locator(".dialogue audio")
        prompt.evaluate("a=>a.play()")
        shot(prompt.evaluate("a=>a.duration")+.3,ROOT/f"static/dialogue/recruiter-{step}.mp3")
        page.get_by_text("Record my reply",exact=True).click()
        page.get_by_text("Stop recording",exact=True).wait_for()
        shot(1)
        page.wait_for_function("window.fixturePlayed === true")
        page.get_by_text("Stop recording",exact=True).click()
        player=page.locator(".private-recorder audio")
        player.wait_for(state="visible")
        if step==1:
            assert page.locator("[data-review]").is_hidden()
        player.evaluate("a=>a.play()")
        page.wait_for_function("document.querySelector('.private-recorder audio').currentTime>.1")
        data=player.evaluate("""async a => {
          const blob=await (await fetch(a.src)).blob();
          return await new Promise(resolve=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.readAsDataURL(blob);});
        }""")
        replay=folder/f"reply{step}.webm"
        replay.write_bytes(base64.b64decode(data))
        assert replay.stat().st_size>1500
        if step==1:
            assert page.locator("select[name=contribution]").count()==0
            page.get_by_text("Did I say what I personally did and give one specific detail?",exact=True).wait_for()
        if step==2:
            page.locator("[name=answer]").nth(1).check()
        page.locator("[name=reviewed]").check()
        page.wait_for_function("document.querySelector('.private-recorder audio').ended")
        page.locator(".primary-turn").scroll_into_view_if_needed()
        shot(player.evaluate("a=>a.currentTime")+.5,replay)
        page.locator(".primary-turn").click()
    assert page.locator(".scene-result li").count()==3
    assert page.locator(".scene-result li",has_text="Self-assessed").count()==3
    shot(3)
    page.get_by_text("Return to my studio").click()
    page.get_by_text("Sign out",exact=True).click()
    page.goto(base+"/speaking/24")
    assert "/account" in page.url
    shot(2)
    page.locator("[name=email]").fill("manu@example.org")
    page.locator("[name=password]").fill("demo-password")
    page.locator("form button").last.click()
    completed=page.locator(".lessonlist a",has_text="Meet a recruiter")
    assert "Completed (self-assessed turns)" in completed.inner_text()
    completed.scroll_into_view_if_needed()
    shot(3)
    completed.click()
    assert page.locator(".scene-result li",has_text="Self-assessed").count()==3
    shot(3)
    export_movie(frames,folder,"voice-only-recruiter.mp4")


if __name__=="__main__":
    logging.getLogger("werkzeug").setLevel(logging.ERROR)
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        folder=Path(temp)
        make_voice_inputs(folder)
        server=make_server("127.0.0.1",0,create_app(dict(PRIVATE_BETA=False,DATABASE=str(folder/"test.db"))))
        threading.Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(channel="chrome",args=["--autoplay-policy=no-user-gesture-required"])
        try:
            page=browser.new_page(viewport=dict(width=390,height=844),is_mobile=True,has_touch=True,reduced_motion="reduce")
            check(page,f"http://127.0.0.1:{server.server_port}",folder)
        finally:
            browser.close()
            server.shutdown()
