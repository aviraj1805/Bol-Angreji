const token = location.hash.slice(1);
if (/^[A-Za-z0-9_-]{32,100}$/.test(token)) {
  document.querySelector('[name=token]').value = token;
  document.getElementById('code-label').hidden = true;
  history.replaceState(null, '', location.pathname);
}
