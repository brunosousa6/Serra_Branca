(() => {
  const toggle = document.querySelector('[data-menu-toggle]');
  const menu = document.querySelector('[data-menu]');
  if (toggle && menu) {
    const setOpen = (open) => {
      menu.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.textContent = open ? 'Fechar' : 'Menu';
    };
    toggle.addEventListener('click', () => setOpen(!menu.classList.contains('open')));
    menu.addEventListener('click', (e) => { if (e.target.closest('a')) setOpen(false); });
    document.addEventListener('click', (e) => {
      if (menu.classList.contains('open') && !e.target.closest('.site-header')) setOpen(false);
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && menu.classList.contains('open')) { setOpen(false); toggle.focus(); }
    });
  }

  // Cabeçalho compacto depois que a página rola.
  const onScroll = () => document.documentElement.classList.toggle('scrolled', scrollY > 80);
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Pedido de orçamento: monta a mensagem no navegador. Nada é enviado a servidores deste site.
  const form = document.querySelector('[data-quote]');
  if (!form) return;

  const wanted = new URLSearchParams(location.search).get('servico');
  const service = form.querySelector('#servico');
  const match = [...service.options].find((o) => wanted && o.dataset.key === wanted);
  if (match) service.value = match.value;

  const buildMessage = () => {
    const lines = ['Olá! Gostaria de um orçamento.', ''];
    form.querySelectorAll('[data-label]').forEach((field) => {
      const value = field.value.trim();
      if (value) lines.push(`${field.dataset.label}: ${value}`);
    });
    return lines.join('\n');
  };

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const text = encodeURIComponent(buildMessage());
    const url = e.submitter && e.submitter.value === 'email'
      ? `mailto:${form.dataset.email}?subject=${encodeURIComponent('Pedido de orçamento pelo site')}&body=${text}`
      : `${form.action}?text=${text}`;
    if (url.startsWith('mailto:')) location.href = url;
    else window.open(url, '_blank', 'noopener');
  });
})();
