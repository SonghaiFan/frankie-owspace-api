// Live console for the public OWSPACE Archive REST API (no dependencies).
(() => {
  const $ = (id) => document.getElementById(id);
  const root = document.getElementById('console');
  if (!root) return;
  const API = () => root.dataset.api;
  const REASON = { 200: 'OK', 204: 'No Content', 302: 'Found', 400: 'Bad Request', 404: 'Not Found', 405: 'Method Not Allowed', 409: 'Conflict', 500: 'Internal Server Error', 502: 'Bad Gateway', 503: 'Service Unavailable' };
  const reason = (r) => r.statusText || REASON[r.status] || '';
  const form = $('req'), dateIn = $('date'), tzIn = $('tz');
  const urlOut = $('url'), status = $('status'), timing = $('timing'), ctype = $('ctype'), cors = $('cors');
  const out = $('out'), shot = $('shot'), img = $('img'), cap = $('cap'), go = $('go'), copyBtn = $('copy');
  const ep = () => form.elements.ep.value;

  function buildUrl() {
    const date = encodeURIComponent(dateIn.value.trim());
    switch (ep()) {
      case 'today': {
        const tz = tzIn.value.trim();
        return `${API()}/api/v1/calendar/today` + (tz ? `?timezone=${encodeURIComponent(tz)}` : '');
      }
      case 'image': return `${API()}/api/v1/calendar/${date}/image`;
      case 'text': return `${API()}/api/v1/calendar/${date}/text`;
      case 'health': return `${API()}/health`;
      default: return `${API()}/api/v1/calendar/${date}`;
    }
  }

  function sync() {
    const kind = ep();
    for (const f of form.querySelectorAll('.field')) f.hidden = !f.dataset.for.split(' ').includes(kind);
    urlOut.textContent = 'GET ' + buildUrl();
  }

  function setStatus(text, kind) { status.textContent = text; status.dataset.kind = kind; }

  function showImage(src, caption) {
    img.onload = () => { cap.textContent = caption; };
    img.onerror = () => { cap.textContent = '图片加载失败：该日期在图片代理处不可用。'; };
    img.src = src; img.alt = caption; cap.textContent = '加载图片…'; shot.hidden = false;
  }

  async function send() {
    const url = buildUrl();
    go.disabled = true; shot.hidden = true; img.removeAttribute('src');
    setStatus('请求中…', 'busy'); timing.textContent = ctype.textContent = cors.textContent = '';
    out.textContent = '';
    const t0 = performance.now();
    let res;
    try {
      res = await fetch(url, { headers: { Accept: 'application/json' }, cache: 'no-store' });
    } catch (err) {
      setStatus('网络错误', 'err');
      cors.textContent = '跨域或网络失败';
      out.textContent = `fetch() 失败：${err.message}\n\n浏览器未拿到响应：可能是网络中断、DNS 或 CORS 被拦截。`;
      go.disabled = false;
      return;
    }
    const ms = Math.round(performance.now() - t0);
    const type = res.headers.get('content-type') || '';
    const kind = res.ok ? 'ok' : res.status >= 500 ? 'err' : 'warn';
    timing.textContent = `${ms} ms`;
    ctype.textContent = type.split(';')[0];
    cors.textContent = '跨域 ✓';
    if (res.redirected) {
      setStatus(`302 → ${res.status} ${reason(res)}`.trim(), kind);
      out.textContent = `HTTP/1.1 302 Found\nLocation: ${res.url}\n\n已跟随重定向 → ${res.status} ${type}`;
      if (res.ok && type.startsWith('image/')) showImage(res.url, '重定向后的图片（wsrv.nl WebP）');
      else out.textContent += '\n\n' + (await res.text()).slice(0, 2000);
      go.disabled = false;
      return;
    }
    setStatus(`${res.status} ${reason(res)}`.trim(), kind);
    const text = await res.text();
    try {
      const data = JSON.parse(text);
      out.textContent = JSON.stringify(data, null, 2);
      if (data && data.imageUrl) showImage(data.imageUrl, `${data.date} · imageUrl`);
    } catch { out.textContent = text.slice(0, 4000); }
    go.disabled = false;
  }

  function curl() {
    const url = buildUrl();
    return ep() === 'image' ? `curl -sI '${url}'` : `curl -s '${url}'`;
  }

  async function copy() {
    const text = curl();
    const legacy = () => {
      const ta = Object.assign(document.createElement('textarea'), { value: text });
      ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.append(ta); ta.select();
      try { return document.execCommand('copy'); } finally { ta.remove(); }
    };
    let ok = false;
    try {
      // Some embedded browsers never settle writeText(); don't let the button hang.
      await Promise.race([navigator.clipboard.writeText(text), new Promise((_, no) => setTimeout(no, 800))]);
      ok = true;
    } catch { ok = legacy(); }
    if (!ok) { window.prompt('复制 curl：', text); return; }
    const label = copyBtn.textContent;
    copyBtn.textContent = '已复制 ✓'; copyBtn.dataset.copied = text;
    setTimeout(() => { copyBtn.textContent = label; }, 1600);
  }

  form.addEventListener('input', sync);
  form.addEventListener('change', sync);
  form.addEventListener('submit', (e) => { e.preventDefault(); send(); });
  copyBtn.addEventListener('click', copy);
  for (const b of form.querySelectorAll('[data-preset]')) {
    b.addEventListener('click', () => {
      const [kind, value] = b.dataset.preset.split(':');
      form.elements.ep.value = kind;
      if (kind === 'today') tzIn.value = value; else dateIn.value = value;
      sync(); send();
    });
  }
  sync();
  send();
})();
