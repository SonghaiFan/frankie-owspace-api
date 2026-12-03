# -*- coding: utf-8 -*-
"""Compact Chinese introduction whose first screen is a live REST API console.

The console calls the public read-only API (owspace-api.songhai.site) from the
browser, so it doubles as a cross-origin check. The archive viewer app (/preview)
and the API service are not part of this build.
"""
from pathlib import Path
import datetime as dt, hashlib, html, re, shutil
from urllib.parse import urlencode

BASE = 'https://songhaifan.github.io/frankie-owspace-api/'
REPO = 'https://github.com/SonghaiFan/frankie-owspace-api'
API = 'https://owspace-api.songhai.site'
OFFICIAL = 'https://www.owspace.com/calendar.html'


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def _thumb(d):
    """Same wsrv.nl proxy the API returns as imageUrl, sized down for the hero."""
    src = f'http://img.owspace.com/Public/uploads/Download/{d.year}/{d:%m%d}.jpg'
    return 'https://wsrv.nl/?' + urlencode({'url': src, 'w': '420', 'output': 'webp', 'q': '80'})


def _leaves(cols=8, rows=5):
    """Real daily calendar images laid out as a table of leaves (decorative)."""
    out, n = [], 0
    for c in range(cols):
        cells = []
        for r in range(rows):
            if (c * rows + r) % 7 == 4:  # leave gaps so the black table shows through
                cells.append('<i class="leaf gap"></i>')
                continue
            # ponytail: fixed 2025 dates, all verified 200 on 2026-12-03; a vanished one hides itself.
            d = dt.date(2025, 1, 3) + dt.timedelta(days=11 * n)
            dim = ' dim' if n % 5 == 2 else ''
            cells.append(f'<img class="leaf{dim}" src="{html.escape(_thumb(d))}" width="420" height="617" alt="" decoding="async" '
                         f'onerror="this.style.visibility=\'hidden\'">')
            n += 1
        out.append('<span class="col">' + ''.join(cells) + '</span>')
    return ''.join(out)


def redesign(repo, out):
    site = repo / 'site'
    shutil.copy(site / 'landing.css', out / 'landing.css')
    shutil.copy(site / 'console.js', out / 'console.js')
    for f in (site / 'assets').glob('*'):
        if f.is_file():
            shutil.copy(f, out / 'media' / f.name)
    csshash, jshash = _hash(site / 'landing.css'), _hash(site / 'console.js')

    for legacy_zh in (False, True):
        path = out / 'zh/index.html' if legacy_zh else out / 'index.html'
        shared = re.search('<nav class="family".*?</nav>', path.read_text(), re.S).group(0)
        pre = '../' if legacy_zh else './'
        title = '单向历 REST API'
        desc = '按日期返回单向历的图片链接与元数据。只读，免密钥，可跨域调用。'
        body = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OWSPACE Archive · {title}</title><meta name="description" content="{desc}">
<meta name="theme-color" content="#0b0b0a">
<link rel="canonical" href="{BASE}">
<meta property="og:title" content="OWSPACE Archive · {title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}"><meta property="og:image" content="{BASE}media/preview.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="{API}"><link rel="preconnect" href="https://wsrv.nl"><link rel="stylesheet" href="{pre}landing.css?v={csshash}">
<script src="{pre}console.js?v={jshash}" defer></script></head>
<body><a class="skip" href="#console">跳至 API 控制台</a>
<header class="masthead"><a class="brand" href="{pre}" translate="no">OWSPACE Archive</a><nav aria-label="主导航"><a href="{API}/preview">档案阅读器</a><a href="{API}/docs">API 文档</a><a href="{REPO}" translate="no">GitHub</a></nav></header>
<main id="main">
<section class="hero" aria-labelledby="title">
<div class="leaves" aria-hidden="true"><div class="sheet">{_leaves()}</div></div>
<div class="hero-copy">
<h1 id="title">单向历<br><span translate="no">REST API</span></h1>
<div class="hero-cta"><a class="cta primary" href="#console">API 控制台</a><a class="cta" href="{API}/preview">档案阅读器 ↗</a></div>
</div>
</section>

<section class="console" id="console" aria-labelledby="console-title" data-api="{API}">
<div class="console-head"><h2 id="console-title">API 控制台</h2><p>{desc}</p></div>
<div class="console-grid">
<form class="req" id="req" novalidate>
<fieldset class="endpoints"><legend class="sr">端点</legend>
<label><input type="radio" name="ep" value="date" checked><code translate="no">/api/v1/calendar/<i>{{date}}</i></code></label>
<label><input type="radio" name="ep" value="today"><code translate="no">/api/v1/calendar/today</code></label>
<label><input type="radio" name="ep" value="image"><code translate="no">/api/v1/calendar/<i>{{date}}</i>/image</code></label>
<label><input type="radio" name="ep" value="health"><code translate="no">/health</code></label>
</fieldset>
<div class="params">
<label class="field" data-for="date image"><span>date <small>YYYY-MM-DD</small></span><input id="date" name="date" value="2025-01-01" autocomplete="off" spellcheck="false" inputmode="numeric"></label>
<label class="field" data-for="today"><span>timezone <small>IANA</small></span><input id="tz" name="timezone" value="Asia/Shanghai" list="tzs" autocomplete="off" spellcheck="false"></label>
<datalist id="tzs"><option value="Asia/Shanghai"><option value="Australia/Melbourne"><option value="Europe/London"><option value="America/New_York"><option value="UTC"></datalist>
<div class="presets" role="group" aria-label="示例请求"><span aria-hidden="true">试试</span><button type="button" data-preset="date:2025-01-01">2025-01-01</button><button type="button" data-preset="today:Australia/Melbourne">墨尔本今天</button><button type="button" data-preset="date:2026-02-30">错误日期</button><button type="button" data-preset="today:Mars/Base">错误时区</button></div>
</div>
<div class="send"><output id="url" class="url" for="date tz" translate="no"></output><div class="buttons"><button type="submit" class="primary" id="go">发送请求</button><button type="button" id="copy">复制 curl</button></div></div>
<noscript><p class="note">控制台需要 JavaScript。也可以直接打开 <a href="{API}/api/v1/calendar/today">{API}/api/v1/calendar/today</a>。</p></noscript>
</form>
<div class="res" id="res" aria-live="polite">
<div class="meta"><span class="status" id="status" data-kind="idle">未请求</span><span id="timing"></span><span id="ctype"></span><span id="cors"></span></div>
<div class="body"><pre id="out" tabindex="0" aria-label="响应内容">按「发送请求」调用线上 API。</pre><figure class="shot" id="shot" hidden><img id="img" alt="" decoding="async"><figcaption id="cap"></figcaption></figure></div>
</div>
</div>
</section>

<section class="reader" aria-labelledby="reader-title">
<div class="reader-text"><h2 id="reader-title">档案阅读器</h2><p>按天翻看单向历。链接加上 <code translate="no">?mode=eink</code> 即为墨水屏模式。</p><a class="go" href="{API}/preview">打开档案阅读器 ↗</a></div>
<a class="reader-shot" href="{API}/preview" tabindex="-1" aria-hidden="true"><img src="{pre}media/preview.png" width="1200" height="1000" alt="" loading="lazy"></a>
</section>

<section class="notes" id="sources" aria-label="说明">
<p>日期有效不等于图片可用。元数据不请求上游，响应标注 <code translate="no">availability: "unverified"</code>；缺失或未来的日期可能在图片代理处返回 404。</p>
<p>完整接口见 <a href="{API}/openapi.json" translate="no">OpenAPI</a>。按年份下载原图并生成 SHA-256 清单的<a href="{REPO}#开发与测试">本地归档脚本</a>在仓库中，不经由 API 提供。</p>
<p>非官方、非营利社区项目。日历内容与图片归单向空间所有，图片经 <span translate="no">wsrv.nl</span> 代理。<a href="{OFFICIAL}">支持官方单向历 ↗</a></p>
</section>
</main>
{shared}
</body></html>'''
        path.write_text(body)
