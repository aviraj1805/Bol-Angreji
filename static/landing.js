const sample = document.querySelector('#sample');
sample.querySelectorAll('[data-answer]').forEach(button => {
  button.addEventListener('click', () => {
    sample.querySelectorAll('[data-answer]').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    sample.querySelector('.demo-feedback').textContent = button.dataset.answer === 'specific'
      ? 'Yes. “I marked” identifies your action. “Blue tape” gives Mira a detail she can picture.'
      : 'Try again. Mira knows the team worked hard. Which reply tells her what you did yourself?';
  });
});

const audio = sample.querySelector('audio');
const preview = document.querySelector('#preview');
const desk = document.querySelector('.listening-desk');
preview.disabled = false;
function updateTransport() {
  const playing = !audio.paused && !audio.ended;
  desk.classList.toggle('playing', playing);
  if (playing) desk.querySelector('.transport strong').textContent = 'Listen to the question';
  preview.setAttribute('aria-label', playing ? 'Pause recruiter prompt' : 'Play recruiter prompt');
  preview.firstElementChild.textContent = playing ? 'Ⅱ' : '▶';
}
preview.addEventListener('click', async () => {
  if (!audio.paused) return audio.pause();
  try {
    await audio.play();
  } catch (error) {
    if (error.name === 'AbortError') return;
    desk.querySelector('.transport strong').textContent = 'Audio unavailable. Read the sample below.';
  }
});
['play', 'pause', 'ended'].forEach(event => audio.addEventListener(event, updateTransport));

const papers = ['#faf4e7','#f3e8d9','#e5eee1','#e9ecdd','#f6eada','#f0e6dc'];
const panels = [...document.querySelectorAll('main > section')];
function updatePaper() {
  const active = panels.findIndex(panel => panel.getBoundingClientRect().bottom > innerHeight * .4);
  document.body.style.setProperty('--studio-paper', papers[active < 0 ? papers.length - 1 : active % papers.length]);
}
const observer = new IntersectionObserver(updatePaper, { rootMargin: '-39% 0px -59% 0px' });
panels.forEach(panel => observer.observe(panel));
updatePaper();

const motionDesk = document.querySelector('.listening-desk');
if (motionDesk && matchMedia('(hover:hover) and (prefers-reduced-motion:no-preference)').matches) {
  motionDesk.addEventListener('pointermove', event => {
    const bounds = motionDesk.getBoundingClientRect();
    motionDesk.style.setProperty('--mx', ((event.clientX - bounds.left) / bounds.width - .5).toFixed(2));
    motionDesk.style.setProperty('--my', ((event.clientY - bounds.top) / bounds.height - .5).toFixed(2));
  });
  motionDesk.addEventListener('pointerleave', () => {
    motionDesk.style.setProperty('--mx', 0);
    motionDesk.style.setProperty('--my', 0);
  });
}
