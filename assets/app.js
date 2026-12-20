/* 안또니오 살림·쇼핑템 — 목록 렌더 · 실시간 검색 · 링크 복사/공유 */
(function () {
  'use strict';

  var listEl = document.getElementById('list');
  var emptyEl = document.getElementById('empty');
  var loadingEl = document.getElementById('loading');
  var searchEl = document.getElementById('search');
  var clearBtn = document.getElementById('clearBtn');
  var copyBtn = document.getElementById('copyBtn');
  var shareBtn = document.getElementById('shareBtn');
  var toastEl = document.getElementById('toast');
  var countEl = document.getElementById('count');

  var CHEVRON =
    '<svg class="card__chevron" viewBox="0 0 24 24" aria-hidden="true">' +
    '<path d="m9.5 6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" ' +
    'stroke-linecap="round" stroke-linejoin="round"/></svg>';

  var ITEMS = [];

  var PLACEHOLDER =
    'data:image/svg+xml;charset=utf-8,' +
    encodeURIComponent(
      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' +
        '<rect width="64" height="64" fill="#F2EDE3"/>' +
        '<text x="32" y="41" font-size="26" text-anchor="middle">🍊</text>' +
      '</svg>'
    );

  function norm(s) {
    return String(s || '').toLowerCase().replace(/[\s\u00a0]+/g, '');
  }

  function itemSearchText(p) {
    return norm([p.num, pad2(p.num), p.title, p.price, p.date, p.tag].join(' '));
  }

  function pad2(n) {
    return String(n).padStart(2, '0');
  }

  function buildCard(p) {
    var li = document.createElement('li');
    var a = document.createElement('a');
    a.className = 'card';
    a.href = p.url;
    a.target = '_blank';
    a.rel = 'noopener noreferrer';

    var meta = [];
    if (p.price) meta.push(p.price);
    if (p.date) meta.push(p.date);

    a.innerHTML =
      '<img class="card__thumb" src="' + p.thumb + '" alt="" width="64" height="64" ' +
      'loading="lazy" decoding="async">' +
      '<div class="card__body">' +
      '<p class="card__title">' + p.num + '. ' + escapeHtml(p.title) + '</p>' +
      (meta.length ? '<p class="card__meta">' + escapeHtml(meta.join(' · ')) + '</p>' : '') +
      '</div>' + CHEVRON;

    li.appendChild(a);

    var img = a.querySelector('img');
    if (img) {
      img.addEventListener('error', function () {
        img.src = PLACEHOLDER;
      }, { once: true });
    }
    return li;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function render(items) {
    var frag = document.createDocumentFragment();
    items.forEach(function (p) {
      frag.appendChild(buildCard(p));
    });
    listEl.textContent = '';
    listEl.appendChild(frag);
    emptyEl.hidden = items.length > 0;
  }

  function filter() {
    var q = norm(searchEl.value);
    clearBtn.hidden = searchEl.value.length === 0;
    document.body.classList.toggle('is-searching', q.length > 0);

    if (!q) {
      render(ITEMS);
      return;
    }

    var isNum = /^[0-9]+$/.test(q);
    var hits;

    if (isNum) {
      var n = parseInt(q, 10);
      hits = ITEMS.filter(function (p) { return p.num === n; });
      if (!hits.length) {
        hits = ITEMS.filter(function (p) { return itemSearchText(p).indexOf(q) !== -1; });
      }
    } else {
      hits = ITEMS.filter(function (p) { return itemSearchText(p).indexOf(q) !== -1; });
    }

    render(hits);
  }

  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('is-on');
    clearTimeout(toast._t);
    toast._t = setTimeout(function () {
      toastEl.classList.remove('is-on');
    }, 2000);
  }

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.top = '-1000px';
        document.body.appendChild(ta);
        ta.select();
        var ok = document.execCommand('copy');
        document.body.removeChild(ta);
        ok ? resolve() : reject(new Error('copy failed'));
      } catch (e) {
        reject(e);
      }
    });
  }

  copyBtn.addEventListener('click', function () {
    copyText(window.location.href)
      .then(function () { toast('링크를 복사했어요'); })
      .catch(function () { toast('복사하지 못했어요. 주소창의 주소를 복사해 주세요.'); });
  });

  shareBtn.addEventListener('click', function () {
    var data = {
      title: document.title,
      text: '안또니오 살림·쇼핑템 — 영상에 나온 제품을 번호로 찾아보세요',
      url: window.location.href
    };
    if (navigator.share) {
      navigator.share(data).catch(function (err) {
        if (err && err.name === 'AbortError') return;
        copyText(data.url).then(function () { toast('링크를 복사했어요'); });
      });
    } else {
      copyText(data.url)
        .then(function () { toast('링크를 복사했어요'); })
        .catch(function () { toast('공유를 지원하지 않는 브라우저예요.'); });
    }
  });

  searchEl.addEventListener('input', filter);
  searchEl.addEventListener('search', filter);
  clearBtn.addEventListener('click', function () {
    searchEl.value = '';
    filter();
    searchEl.focus();
  });

  fetch('data/products.json', { cache: 'no-cache' })
    .then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return r.json();
    })
    .then(function (data) {
      ITEMS = (data.products || []).slice().sort(function (a, b) { return b.num - a.num; });
      if (countEl) countEl.textContent = ITEMS.length + '개';
      loadingEl.hidden = true;
      filter();
    })
    .catch(function () {
      loadingEl.hidden = true;
      listEl.textContent = '';
      emptyEl.hidden = false;
      emptyEl.innerHTML = '목록을 불러오지 못했어요.<br><span>잠시 뒤 새로고침해 주세요.</span>';
    });
})();
