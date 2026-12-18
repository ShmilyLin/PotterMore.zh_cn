(() => {
  const {index, topics} = archiveData;
  const home = document.querySelector('#library');
  const nav = document.querySelector('nav');
  const menu = document.querySelector('.menu');
  const form = document.querySelector('form');
  const input = form.elements.q;
  const results = document.querySelector('#results');
  const narrow = matchMedia('(max-width: 800px)');
  const prefix = document.body.dataset.prefix;

  function toggleMenu(open) {
    nav.classList.toggle('open', open);
    menu.setAttribute('aria-expanded', open);
    menu.setAttribute('aria-label', open ? '收起导航' : '展开导航');
  }
  function closeSearch() {
    form.classList.remove('active');
    results.hidden = true;
  }
  function normalize(value) {
    return value.normalize('NFKC').toLowerCase().replace(/[\s·.，。、‘’']/gu, '');
  }
  const keys = index.map(([title, en,, text]) => [normalize(title+en), normalize(text)]);
  function matches(query) {
    const term = normalize(query);
    const names = [], bodies = [];
    keys.forEach(([title, text], id) => {
      if (title.includes(term)) names.push(id);
      else if (text.includes(term)) bodies.push(id);
    });
    return names.concat(bodies);
  }
  function suggest() {
    const value = input.value.trim();
    results.replaceChildren();
    results.hidden = !value;
    if (!value) return;
    const ids = matches(value);
    for (const id of ids.slice(0,6)) {
      const link = document.createElement('a');
      link.href = prefix + index[id][2];
      link.textContent = index[id][0];
      results.append(link);
    }
    const total = document.createElement(ids.length ? 'a' : 'span');
    total.textContent = ids.length ? '查看全部结果（'+ids.length+'）' : '没有找到相关文章';
    if (ids.length) total.href = prefix+'index.html?q='+encodeURIComponent(value)+'#library';
    results.append(total);
  }
  menu.hidden = form.hidden = false;
  menu.addEventListener('click', () => {
    closeSearch();
    toggleMenu(!nav.classList.contains('open'));
  });
  input.addEventListener('input',suggest);
  input.addEventListener('focus',suggest);
  form.addEventListener('focusout', e => {
    if (!form.contains(e.relatedTarget)) results.hidden = true;
  });
  form.addEventListener('submit', e => {
    if (narrow.matches && !form.classList.contains('active') || !input.value.trim()) {
      e.preventDefault();
      toggleMenu(false);
      form.classList.add('active');
      input.focus();
    }
  });
  document.addEventListener('pointerdown', e => {
    if (!form.contains(e.target)) closeSearch();
    if (!nav.contains(e.target) && !menu.contains(e.target)) toggleMenu(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (nav.classList.contains('open')) {
      toggleMenu(false);
      menu.focus();
    } else if (form.contains(document.activeElement)) {
      closeSearch();
      (narrow.matches ? form.querySelector('button') : input).focus();
      results.hidden = true;
    }
  });
  window.addEventListener('pageshow', () => {closeSearch(); toggleMenu(false);});
  if (!home) return;

  const grid = home.querySelector('.grid');
  const cards = new Map([...document.querySelectorAll('.card')].map(card => [Number(card.dataset.id), card]));
  const more = home.querySelector('#more');
  const params = new URLSearchParams(location.search);
  const query = params.get('q')?.trim();
  const which = params.get('topic');
  const topic = /^\d+$/.test(which) ? Object.keys(topics)[Number(which)] : undefined;
  const filtered = !!(topic || query);
  if (filtered) {
    const main = document.querySelector('#opening');
    // Reuse the same covers as the featured layout, including the spotlight.
    const first = cards.get(1).cloneNode(true);
    first.dataset.id = '0';
    first.href = index[0][2];
    first.querySelector('img').src = main.querySelector('.lake img').src;
    first.querySelector('h3').textContent = index[0][0];
    cards.set(0, first);
    const selection = query ? matches(query) : topics[topic];
    grid.replaceChildren(...selection.map(id => cards.get(id)));
    main.hidden = true;
    home.classList.add('filtered');
    document.querySelector('#label').textContent = query ? '“'+query+'”的搜索结果' : topic;
    if (query) input.value = query;
    else nav.children[Number(which)+1].setAttribute('aria-current','page');
    const summary = document.querySelector('#summary');
    summary.hidden = false;
    const reset = document.createElement('a');
    reset.href = 'index.html';
    reset.textContent = '全部文章';
    summary.append(selection.length ? '共 '+selection.length+' 篇　' : '没有找到相关文章，请换一个关键词。　',reset);
  } else {
    nav.firstElementChild.setAttribute('aria-current','page');
  }
  const batch = 9;
  const pages = [...grid.children];
  function reveal(count) {
    pages.forEach((card, i) => { card.hidden = i >= count; });
    more.hidden = count >= pages.length;
  }
  let shown = Math.max(batch, history.state?.shown || 0);
  reveal(shown);
  more.addEventListener('click', () => {
    const next = pages[shown];
    shown += batch;
    reveal(shown);
    history.replaceState({shown},'');
    next?.focus({preventScroll:true});
    next?.scrollIntoView({block:'nearest'});
  });
})();
