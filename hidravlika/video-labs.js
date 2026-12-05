(() => {
  'use strict';
  const choices = [...document.querySelectorAll('[data-lab]')];
  const panels = [...document.querySelectorAll('[data-panel]')];
  const players = [...document.querySelectorAll('video, audio')];
  let active;
  const normalize = value => value.normalize('NFKC').toLocaleLowerCase('hy').replace(/և/g, 'եւ').replace(/\s+/g, ' ').trim();

  function selectLab(number, updateHash = false) {
    const panel = panels.find(item => item.dataset.panel === String(number));
    if (!panel) return;
    active = String(number);
    panels.forEach(item => {
      item.hidden = item !== panel;
      if (item !== panel) item.querySelectorAll('video, audio').forEach(player => player.pause());
    });
    choices.forEach(choice => {
      const selected = choice.dataset.lab === active;
      choice.classList.toggle('is-active', selected);
      if (selected) choice.setAttribute('aria-current', 'true');
      else choice.removeAttribute('aria-current');
    });
    if (updateHash) history.pushState(null, '', `#lab${number}`);
  }
  function followHash() {
    const match = location.hash.match(/^#lab(6|7|8|9|10)(?:-|$)/);
    selectLab(match ? match[1] : 6);
    if (match) {
      const target = document.getElementById(location.hash.slice(1));
      if (target && !target.classList.contains('lab-panel')) target.scrollIntoView({block: 'start'});
    }
  }
  choices.forEach(choice => choice.addEventListener('click', event => {
    event.preventDefault();
    selectLab(choice.dataset.lab, true);
  }));
  window.addEventListener('hashchange', followHash);
  window.addEventListener('popstate', followHash);
  followHash();

  document.querySelectorAll('[data-seek]').forEach(button => button.addEventListener('click', () => {
    const number = button.dataset.player;
    selectLab(number);
    const audio = button.hasAttribute('data-audio');
    const player = document.getElementById(`${audio ? 'audio' : 'video'}-${number}`);
    const message = document.getElementById(`${audio ? 'audio-message' : 'message'}-${number}`);
    message.textContent = '';
    player.currentTime = Number(button.dataset.seek);
    player.play().catch(error => {
      if (error.name === 'NotAllowedError') message.textContent = 'Հատվածն ընտրված է։ Սեղմիր նվագարկման կոճակը։';
    });
    player.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center'});
    player.focus({preventScroll: true});
  }));
  document.querySelectorAll('.playback-rate').forEach(select => select.addEventListener('change', () => {
    document.getElementById(`video-${select.dataset.player}`).playbackRate = Number(select.value);
  }));
  players.forEach(player => {
    const number = player.closest('[data-panel]').dataset.panel;
    const isVideo = player.tagName === 'VIDEO';
    player.addEventListener('play', () => {
      players.filter(other => other !== player).forEach(other => other.pause());
    });
    if (isVideo) player.addEventListener('ratechange', () => {
      const select = document.querySelector(`.playback-rate[data-player="${number}"]`);
      if ([...select.options].some(option => Number(option.value) === player.playbackRate)) select.value = String(player.playbackRate);
    });
    const showError = () => {
      const message = document.getElementById(`${isVideo ? 'message' : 'audio-message'}-${number}`);
      message.textContent = isVideo
        ? 'Տեսանյութը չբեռնվեց։ Փորձիր ներբեռնել ֆայլը։'
        : 'Ձայնագրությունը չբեռնվեց։ Փորձիր ներբեռնել ֆայլը։';
    };
    player.addEventListener('error', showError);
    player.querySelector('source')?.addEventListener('error', showError);
  });
  document.querySelectorAll('[data-questions]').forEach(section => {
    const number = section.dataset.questions;
    const search = section.querySelector('[data-search]');
    const questions = [...section.querySelectorAll('.question')];
    const index = new Map(questions.map(question => [question, normalize(question.textContent)]));
    const update = () => {
      const words = normalize(search.value).split(' ').filter(Boolean);
      let visible = 0;
      questions.forEach(question => {
        question.hidden = !words.every(word => index.get(question).includes(word));
        if (!question.hidden) visible++;
      });
      section.querySelector('[data-status]').textContent = `${visible} հարց՝ ${questions.length}-ից`;
      section.querySelector('[data-empty]').hidden = visible !== 0;
    };
    search.addEventListener('input', update);
    section.querySelector('[data-random]').addEventListener('click', () => {
      const visible = questions.filter(question => !question.hidden);
      if (!visible.length) { search.focus(); return; }
      const question = visible[Math.floor(Math.random() * visible.length)];
      question.open = false;
      question.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center'});
      question.querySelector('summary').focus({preventScroll: true});
    });
  });
})();
