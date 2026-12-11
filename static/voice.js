document.querySelectorAll('.narration').forEach(box => {
  const audio = box.querySelector('audio');
  const speed = box.querySelector('.speed');
  const apply = () => {
    audio.defaultPlaybackRate = Number(speed.value);
    audio.playbackRate = Number(speed.value);
  };
  apply();
  audio.addEventListener('loadedmetadata', apply);
  speed.addEventListener('change', async () => {
    apply();
    speed.disabled = true;
    try {
      const body = new URLSearchParams({speed: speed.value, csrf: document.querySelector('[name=csrf]').value});
      const response = await fetch('/narration-speed', {method:'POST',body,keepalive:true});
      if (!response.ok) throw Error();
    } catch {
      const message = document.createElement('small');
      message.setAttribute('role','status');
      message.textContent = 'Speed changed for this chapter. Could not save your preference.';
      box.append(message);
    } finally {
      speed.disabled = false;
    }
  });
});

document.querySelectorAll('.voice').forEach(box => {
  const button = box.querySelector('button');
  const status = box.querySelector('[data-status]');
  const audio = box.querySelector('audio');
  const form = box.closest('form');
  const mode = box.querySelector('[name=mode]');
  const review = box.querySelector('[data-review]');
  const written = form?.querySelector('[data-written]');
  const toggle = box.querySelector('[data-type]');
  const submit = form?.querySelector('button:not([type=button])');
  const afterPlayback = box.hasAttribute('data-after-playback');
  const sharedReview = box.hasAttribute('data-shared-review');
  const submitLabel = submit?.textContent;
  let played = false;
  let recorder, clip, timer;
  const fallback = written ? 'Type your reply in the answer box.' :
    mode ? 'Choose your response below.' : 'Speak aloud and continue with your own review.';
  function setMode(voice) {
    if (!mode) return;
    mode.value = voice ? 'voice' : 'typed';
    if (written) {
      written.hidden = voice;
      written.querySelector('textarea').disabled = voice;
    }
    if (toggle) toggle.textContent = voice ? 'Type instead' : 'Use my microphone';
    review.hidden = voice ? (!clip || (afterPlayback && !played)) : !sharedReview;
    review.querySelector('input').disabled = review.hidden;
    if (submit) {
      submit.disabled = voice && review.hidden;
      if (afterPlayback) submit.textContent = voice ? 'Save as self-assessed' : submitLabel;
    }
  }
  if (afterPlayback) audio.addEventListener('ended', () => {
    played = true;
    setMode(mode.value === 'voice');
    status.textContent = 'Check your reply below, or record again.';
  });
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
    button.hidden = true;
    setMode(false);
    status.textContent = 'Recording is unavailable here. ' + fallback;
    return;
  }
  if (toggle) {
    toggle.hidden = false;
    toggle.onclick = () => {
      setMode(mode.value !== 'voice');
      if (!written.hidden) written.querySelector('textarea').focus();
    };
  }
  setMode(Boolean(written && !written.querySelector('textarea').value));
  button.onclick = async () => {
    if (recorder?.state === 'recording') { recorder.stop(); return; }
    button.disabled = true;
    let stream;
    if (toggle) toggle.disabled = true;
    try {
      document.querySelectorAll('audio').forEach(player => player.pause());
      stream = await navigator.mediaDevices.getUserMedia({audio:true});
      recorder = new MediaRecorder(stream);
      if (clip) URL.revokeObjectURL(clip);
      clip = null;
      played = false;
      audio.hidden = true;
      audio.removeAttribute('src');
      if (review) {
        review.querySelector('input').checked = false;
      }
      setMode(true);
      const chunks = [];
      recorder.ondataavailable = event => chunks.push(event.data);
      recorder.onstop = () => {
        clearTimeout(timer);
        stream.getTracks().forEach(track => track.stop());
        if (toggle) toggle.disabled = false;
        const blob = new Blob(chunks,{type:recorder.mimeType});
        if (!blob.size) {
          status.textContent = 'No recording was captured. Try again. ' + fallback;
          setMode(false);
          button.textContent = 'Record my reply';
          return;
        }
        clip = URL.createObjectURL(blob);
        audio.src = clip;
        audio.hidden = false;
        setMode(true);
        button.textContent = 'Record again';
        status.textContent = 'Listen back before you continue. Audio stays on this page.';
      };
      recorder.start();
      button.textContent = 'Stop recording';
      status.textContent = 'Recording · up to two minutes';
      timer = setTimeout(() => { if (recorder.state === 'recording') recorder.stop(); },120000);
    } catch {
      stream?.getTracks().forEach(track => track.stop());
      if (toggle) toggle.disabled = false;
      setMode(false);
      status.textContent = 'Microphone unavailable. ' + fallback;
    } finally { button.disabled = false; }
  };
});
