// Progressive enhancements: the entire article and navigation work without JavaScript.
const headings = [...document.querySelectorAll('h1[id], h2[id]')];
const links = [...document.querySelectorAll('.contents a')];
const details = document.querySelector('.contents details');
if (matchMedia('(max-width: 900px)').matches) details.open = false;
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver(entries => {
    const visible = entries.filter(entry => entry.isIntersecting);
    if (!visible.length) return;
    const current = visible[0].target.id;
    links.forEach(link => {
      if (link.hash === `#${current}`) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }, { rootMargin: '0px 0px -65% 0px' });
  headings.forEach(heading => observer.observe(heading));
}
document.querySelectorAll('.copy-code').forEach(button => {
  if (!navigator.clipboard || !window.isSecureContext) return;
  button.hidden = false;
  button.addEventListener('click', async () => {
    const block = button.closest('.code-block');
    const status = block.querySelector('.copy-status');
    try {
      await navigator.clipboard.writeText(block.querySelector('code').textContent);
      status.textContent = 'Code copied.';
    } catch {
      status.textContent = 'Copy unavailable. Select the code and copy it manually.';
    }
  });
});
