# -*- coding: utf-8 -*-
"""Compact Chinese introduction whose first screen is a live REST API console.

The console calls the public read-only API (owspace-api.songhai.site) from the
browser, so it doubles as a cross-origin check. The archive viewer app (/preview)
and the API service are not part of this build.
"""
from pathlib import Path
import hashlib, html, re, shutil

BASE = 'https://songhaifan.github.io/frankie-owspace-api/'
REPO = 'https://github.com/SonghaiFan/frankie-owspace-api'
API = 'https://owspace-api.songhai.site'
OFFICIAL = 'https://www.owspace.com/calendar.html'


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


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
        desc = '在线调用只读单向历 API：选日期与时区、发请求、看状态与响应、复制 curl。'
        body = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OWSPACE Archive · {title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}">
<meta property="og:title" content="OWSPACE Archive · {title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}"><meta property="og:image" content="{BASE}media/preview.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="{API}"><link rel="stylesheet" href="{pre}landing.css?v={csshash}">
<script src="{pre}console.js?v={jshash}" defer></script></head>
<body><a class="skip" href="#console">跳至 API 控制台</a>
<header class="masthead"><a class="brand" href="{pre}">OWSPACE Archive</a><nav aria-label="主导航"><a href="{API}/preview">档案阅读器</a><a href="{API}/docs">API 文档</a><a href="{REPO}">GitHub</a></nav></header>
<main id="main">
<section class="intro" aria-labelledby="title"><h1 id="title">单向历 REST API</h1><p class="deck">只读、免密钥、允许跨域。按日期返回单向历图片链接与元数据——下面直接在浏览器里调用线上服务。</p></section>

<section class="console" id="console" aria-label="API 控制台" data-api="{API}">
<form class="req" id="req" novalidate>
<fieldset class="endpoints"><legend>端点</legend>
<label><input type="radio" name="ep" value="date" checked><code>/api/v1/calendar/<i>{{date}}</i></code></label>
<label><input type="radio" name="ep" value="today"><code>/api/v1/calendar/today</code></label>
<label><input type="radio" name="ep" value="image"><code>/api/v1/calendar/<i>{{date}}</i>/image</code></label>
<label><input type="radio" name="ep" value="health"><code>/health</code></label>
</fieldset>
<div class="params">
<label class="field" data-for="date image"><span>date <small>YYYY-MM-DD</small></span><input id="date" name="date" value="2025-01-01" autocomplete="off" spellcheck="false" inputmode="numeric"></label>
<label class="field" data-for="today"><span>timezone <small>IANA</small></span><input id="tz" name="timezone" value="Asia/Shanghai" list="tzs" autocomplete="off" spellcheck="false"></label>
<datalist id="tzs"><option value="Asia/Shanghai"><option value="Australia/Melbourne"><option value="Europe/London"><option value="America/New_York"><option value="UTC"></datalist>
<div class="presets" aria-label="示例"><span>示例</span><button type="button" data-preset="date:2025-01-01">2025-01-01</button><button type="button" data-preset="today:Australia/Melbourne">今天 · 墨尔本</button><button type="button" data-preset="date:2026-02-30">错误日期</button><button type="button" data-preset="today:Mars/Base">错误时区</button></div>
</div>
<div class="send"><output id="url" class="url" for="date tz"></output><div class="buttons"><button type="submit" class="primary" id="go">发送请求</button><button type="button" id="copy">复制 curl</button></div></div>
<noscript><p class="note">控制台需要 JavaScript。也可以直接打开 <a href="{API}/api/v1/calendar/today">{API}/api/v1/calendar/today</a>。</p></noscript>
</form>
<div class="res" id="res" aria-live="polite">
<div class="meta"><span class="status" id="status" data-kind="idle">未请求</span><span id="timing"></span><span id="ctype"></span><span id="cors"></span></div>
<div class="body"><pre id="out" tabindex="0">按「发送请求」调用线上 API。</pre><figure class="shot" id="shot" hidden><img id="img" alt="" decoding="async"><figcaption id="cap"></figcaption></figure></div>
</div>
</section>

<section class="links" aria-label="更多入口">
<a class="card app" href="{API}/preview"><img src="{pre}media/preview.png" width="1200" height="1000" alt="OWSPACE Archive 档案阅读器界面，显示一页单向历。" loading="lazy"><span><strong>档案阅读器 ↗</strong>按天翻看单向历，支持 <code>?mode=eink</code> 墨水屏模式。</span></a>
<a class="card" href="{API}/docs"><span><strong>API 文档 ↗</strong>交互文档与接入示例。</span></a>
<a class="card" href="{API}/openapi.json"><span><strong>OpenAPI ↗</strong>今天、指定日期、图片重定向与健康检查。</span></a>
<a class="card" href="{REPO}#开发与测试"><span><strong>本地归档 ↗</strong>按年份下载原图并生成带 SHA-256 的清单（不经由 API 提供）。</span></a>
</section>

<section class="notes" id="sources"><p><strong>日期有效 ≠ 图片可用。</strong>元数据不请求上游，响应标注 <code>availability: "unverified"</code>；缺失或未来的日期可能在图片代理处 404。</p><p>非官方、非营利社区项目。日历内容与图片归单向空间所有，图片代理由 wsrv.nl 提供。<a href="{OFFICIAL}">支持官方单向历 ↗</a></p></section>
</main>
<footer><span>OWSPACE Archive</span><a href="{REPO}">项目源码 ↗</a></footer>{shared}
</body></html>'''
        path.write_text(body)
