(() => {
  'use strict';
  const tools = document.getElementById('collection-tools');
  const search = document.getElementById('subject-search');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const cards = [...document.querySelectorAll('.subject-card')];
  const status = document.getElementById('filter-status');
  const count = document.getElementById('subject-count');
  const empty = document.getElementById('empty-state');
  let category = 'all';
  // Treat both spellings of the Armenian ligature «և» equally.
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase('hy').replace(/և/g, 'եւ').replace(/\s+/g, ' ').trim();
  const index = new Map(cards.map(card => [card, normalize(card.textContent)]));
  function update() {
    const words = normalize(search.value).split(' ').filter(Boolean);
    let visible = 0;
    cards.forEach(card => {
      const matches = (category === 'all' || category === card.dataset.category)
        && words.every(word => index.get(card).includes(word));
      card.hidden = !matches;
      if (matches) visible++;
    });
    filters.forEach(button => {
      const active = category === button.dataset.filter;
      button.classList.toggle('active', active);
      button.setAttribute('aria-pressed', String(active));
    });
    count.textContent = `${String(visible).padStart(2, '0')} առարկա`;
    status.textContent = `Ցուցադրված է ${visible} առարկա՝ ${cards.length}-ից։`;
    empty.hidden = visible !== 0;
  }
  filters.forEach(button => button.addEventListener('click', () => {
    category = button.dataset.filter;
    update();
  }));
  search.addEventListener('input', update);
  document.getElementById('reset-search').addEventListener('click', () => {
    category = 'all';
    search.value = '';
    update();
    search.focus();
  });
  tools.hidden = false;
  update();
})();
