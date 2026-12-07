const search = document.querySelector('.library-search');
const statusLine = document.querySelector('#library-status');
const chapters = Array.from(document.querySelectorAll('.chapter'));
let previousState;
search.hidden = false;
search.querySelector('input').addEventListener('input', event => {
  const term = event.target.value.trim().toLowerCase();
  if (term && !previousState) previousState = chapters.map(chapter => chapter.open);
  let count = 0;
  chapters.forEach((chapter, index) => {
    const lessons = Array.from(chapter.querySelectorAll('.lessonlist a'));
    let matches = 0;
    lessons.forEach(lesson => {
      lesson.hidden = !lesson.querySelector('b').textContent.toLowerCase().includes(term);
      if (!lesson.hidden) matches++;
    });
    count += matches;
    chapter.hidden = Boolean(term) && !matches;
    if (term) chapter.open = Boolean(matches);
    else if (previousState) chapter.open = previousState[index];
  });
  statusLine.hidden = !term;
  statusLine.textContent = count ? count + (count === 1 ? ' lesson found' : ' lessons found') : 'No lessons match your search.';
  if (!term) previousState = null;
});
