(() => {
  'use strict';

  const SIZE_ORDER = ['SS', 'S', 'M', 'L', 'LW', 'XL'];
  const STALE_MIN = 60; // これより古いデータは強調表示
  const $ = (s) => document.querySelector(s);
  const el = (tag, attrs = {}, ...children) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v == null || v === false) continue;
      if (k === 'class') n.className = v; else n.setAttribute(k, v === true ? '' : v);
    }
    for (const c of children.flat()) if (c != null && c !== false) n.append(c);
    return n;
  };

  // 空き状態: free=0 → 満杯 / free<=2 または 設置数の2割以下 → 残りわずか / それ以外 → 空きあり
  function status(v) {
    if (!v || typeof v.free !== 'number') return 'na';
    if (v.free === 0) return 'full';
    if (v.free <= 2) return 'few';
    if (typeof v.total === 'number' && v.total > 0 && v.free / v.total <= 0.2) return 'few';
    return 'ok';
  }
  const LABEL = { ok: '空きあり', few: '残りわずか', full: '満杯', na: '不明' };

  function stationStatus(st) {
    if (st.status !== 'ok') return 'na';
    const ss = Object.values(st.sizes || {}).map(status);
    if (ss.includes('ok')) return 'ok';
    if (ss.includes('few')) return 'few';
    if (ss.includes('full')) return 'full';
    return 'na';
  }

  function sizePill(size, v, cls = 'size-pill') {
    const s = status(v);
    const num = typeof v.total === 'number' ? `${v.free}/${v.total}` : `空き${v.free}`;
    const title = `${size}: ${LABEL[s]}（` + (typeof v.total === 'number' ? `設置${v.total}・空き${v.free}` : `空き${v.free}・設置数は非公開`) + (v.price_yen ? `・目安¥${v.price_yen.toLocaleString()}` : '') + '）';
    return el('span', { class: `pill ${cls} st-${s}`, title, 'aria-label': title },
      el('span', { class: 'sz' }, size), el('span', { class: 'num' }, num));
  }

  function sortedSizes(sizes) {
    return SIZE_ORDER.filter((k) => sizes && sizes[k]).map((k) => [k, sizes[k]]);
  }

  function fmtTime(iso) {
    const d = new Date(iso);
    if (isNaN(d)) return iso;
    return d.toLocaleString('ja-JP', { timeZone: 'Asia/Tokyo', year: 'numeric', month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' });
  }
  function ago(iso) {
    const m = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
    if (!isFinite(m)) return { text: '', stale: false };
    if (m < 1) return { text: '（たった今）', stale: false };
    if (m < 60) return { text: `（${m}分前）`, stale: false };
    const h = Math.floor(m / 60);
    if (h < 48) return { text: `（約${h}時間前・古い情報です）`, stale: m >= STALE_MIN };
    return { text: `（${Math.floor(h / 24)}日前・古い情報です）`, stale: true };
  }

  function card(st) {
    const head = el('div', { class: 'card-head' },
      el('div', {},
        el('h3', { class: 'card-title' }, stName(st)),
        st.place ? el('p', { class: 'card-place' }, st.place + (st.inside_gate === true ? '（改札内）' : st.inside_gate === false ? '（改札外）' : '')) : null),
      el('span', { class: `pill summary-pill st-${stationStatus(st)}` }, st.status === 'ok' ? LABEL[stationStatus(st)] : '取得失敗'));

    const meta = el('div', { class: 'meta' },
      el('span', { class: 'tag' }, st.operator),
      el('span', { class: 'tag' }, st.area),
      el('span', { class: 'tag kind' }, st.source === 'multiecube' ? '予約可能な空き' : '現物扉の空き'));

    const n = el('article', { class: 'card' + (st.status !== 'ok' ? ' is-error' : '') }, head, meta);

    if (st.status === 'ok') {
      n.append(el('div', { class: 'sizes' }, sortedSizes(st.sizes).map(([k, v]) => sizePill(k, v))));
      if (st.spots && st.spots.length > 1) {
        n.append(el('details', { class: 'spots' },
          el('summary', {}, `設置場所別（${st.spots.length}か所）`),
          st.spots.map((sp) => el('div', { class: 'spot' },
            el('p', { class: 'spot-name' }, sp.name),
            el('div', { class: 'sizes' }, sortedSizes(sp.sizes).map(([k, v]) => sizePill(k, v, '')))))));
      }
    } else {
      n.append(el('p', { class: 'err' }, '空き状況を取得できませんでした。公式ページでご確認ください。'));
    }

    n.append(el('div', { class: 'card-foot' },
      el('span', {}, st.site_time ? `公式表示：${st.site_time} 現在` : ''),
      el('a', { class: 'official', href: st.source_url, target: '_blank', rel: 'noopener noreferrer' }, '公式ページで確認 ↗')));
    return n;
  }

  // 検索用にひらがな/カタカナ・全角半角・「駅」の有無を吸収
  function norm(s) {
    return (s || '').normalize('NFKC').toLowerCase()
      .replace(/[ァ-ヶ]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x60))
      .replace(/[\s〈〉()（）・]/g, '').replace(/駅/g, '');
  }

  // 運営元で「東京」「東京駅」と表記が違うので、表示と並び順は「駅」を外して揃える
  const stName = (st) => (st.station || st.name || '').replace(/駅$/, '');

  let DATA = null;

  function render() {
    const q = norm($('#q').value);
    const area = $('#area').value;
    const source = $('#source').value;
    const onlyFree = $('#only-free').checked;

    const items = DATA.stations.filter((st) => {
      if (area && st.area !== area) return false;
      if (source && st.source !== source) return false;
      if (onlyFree && !['ok', 'few'].includes(stationStatus(st))) return false;
      if (q && !norm(`${st.station} ${st.name} ${st.place || ''}`).includes(q)) return false;
      return true;
    });

    const list = $('#list');
    list.replaceChildren(...items.map(card));
    $('#empty').hidden = items.length > 0;
    const okCount = items.filter((s) => s.status === 'ok').length;
    $('#count').textContent = `${items.length}件を表示（うち取得失敗 ${items.length - okCount}件）／全${DATA.stations.length}件`;
  }

  function setup(data) {
    DATA = data;
    // 並び順: エリア → 駅名 → 運営
    const areaIdx = new Map((data.areas || []).map((a, i) => [a, i]));
    data.stations.sort((a, b) =>
      (areaIdx.get(a.area) ?? 99) - (areaIdx.get(b.area) ?? 99)
      || stName(a).localeCompare(stName(b), 'ja')
      || (a.source || '').localeCompare(b.source || ''));

    $('#fetched-at').textContent = fmtTime(data.fetched_at);
    const tick = () => { const a = ago(data.fetched_at); const n = $('#fetched-ago'); n.textContent = a.text; n.classList.toggle('stale', a.stale); };
    tick(); setInterval(tick, 60000);

    const present = new Set(data.stations.map((s) => s.area));
    for (const a of data.areas || []) if (present.has(a)) $('#area').append(el('option', { value: a }, a));
    for (const s of data.sources) $('#source').append(el('option', { value: s.id }, s.name));

    $('#sources').replaceChildren(...data.sources.map((s) => el('li', {},
      el('a', { href: s.url, target: '_blank', rel: 'noopener noreferrer' }, s.name),
      `：${s.availability_kind}。取得 ${fmtTime(s.fetched_at || data.fetched_at)}、${s.listed}件中 ${s.ok}件取得` + (s.failed ? `（${s.failed}件失敗）` : '') + (s.scope ? `。範囲：${s.scope}` : ''))));

    // URL の ?q=新宿&area=… で初期状態を指定できる（共有用）
    const params = new URLSearchParams(location.search);
    if (params.get('q')) $('#q').value = params.get('q');
    if (params.get('area')) $('#area').value = params.get('area');
    if (params.get('source')) $('#source').value = params.get('source');
    for (const id of ['#q', '#area', '#source', '#only-free']) $(id).addEventListener('input', render);
    render();
  }

  fetch('data.json', { cache: 'no-store' })
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(setup)
    .catch((e) => {
      $('#fetched-at').textContent = '取得できませんでした';
      $('#list').replaceChildren(el('p', { class: 'empty' }, `data.json を読み込めませんでした（${e.message}）。python3 fetch.py を実行してから、ローカルサーバ経由で開いてください。`));
    });
})();
