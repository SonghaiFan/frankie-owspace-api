# -*- coding: utf-8 -*-
"""Compact Chinese introduction whose first screen is a live REST API console.

The console calls the public read-only API (owspace-api.songhai.site) from the
browser, so it doubles as a cross-origin check. The archive viewer app (/preview)
and the API service are not part of this build.
"""
from pathlib import Path
import hashlib, html, re, shutil, sys

BASE = 'https://songhaifan.github.io/frankie-owspace-api/'
REPO = 'https://github.com/SonghaiFan/frankie-owspace-api'
API = 'https://owspace-api.songhai.site'
OFFICIAL = 'https://www.owspace.com/calendar.html'


def _hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


# Hero leaves: special days picked from the local OWSPACE archive (data/images, gitignored),
# one of each page style 2016-2026 (incl. two 2022 portrait pages), shipped as small grayscale
# thumbnails so the hero never depends on a third-party proxy. Column-major, 3 columns x 4;
# the columns drift in an endless loop (middle one the other way), and at the first frame and
# under reduced motion the middle column's second leaf (王小波 70th birthday) sits at the sheet
# centre, which is the visible centre of a phone.
# Regenerate from the originals: python3 site/landing.py --leaves data/images
LEAVES = [('2016-02-14', 638), ('2023-09-29', 638), ('2019-10-01', 638), ('2024-12-25', 680),
          ('2026-01-01', 646), ('2022-05-13', 641), ('2023-12-22', 638), ('2020-02-29', 641),
          ('2022-02-01', 641), ('2022-05-24', 641), ('2025-12-31', 646), ('2021-02-12', 641)]
LEAF_W = 440


def make_leaves(archive, assets):
    from PIL import Image  # maintenance only; the Pages build never imports PIL
    for d, _ in LEAVES:
        im = Image.open(Path(archive) / d[:4] / f'{d}.jpg').convert('L')
        im = im.resize((LEAF_W, round(im.height * LEAF_W / im.width)), Image.LANCZOS)
        im.save(Path(assets) / f'leaf-{d}.webp', 'WEBP', quality=70, method=6)
        print(d, im.size)


def _leaves(pre):
    """Real calendar leaves on the black table (decorative). Each column repeats its four
    leaves three times so the CSS drift can loop seamlessly; the browser fetches each file once."""
    imgs = [f'<img class="leaf" src="{pre}media/leaf-{d}.webp" width="{LEAF_W}" height="{h}" alt=""'
            + (' fetchpriority="high">' if i == 5 else ' decoding="async">') for i, (d, h) in enumerate(LEAVES)]
    return ''.join('<span class="col">' + ''.join(imgs[c:c + 4]) * 3 + '</span>' for c in (0, 4, 8))


def lockup(home):
    """Frankie API family lockup on one line: the vetted handwritten signature (site/frankie-signature.svg, a
    verbatim copy of frankie-tarot-api/public/frankie-signature.svg) tight against tracked API, a one-pixel
    divider, then this product, Calendar. Inlined so the signature takes the masthead colour via currentColor."""
    d = re.search(r'<path d="([^"]+)"', (Path(__file__).parent / 'frankie-signature.svg').read_text()).group(1)
    sig = ('<svg class="sig" viewBox="0 0 481 164" width="72" height="25" fill="currentColor" fill-rule="evenodd" '
           f'clip-rule="evenodd" aria-hidden="true" focusable="false"><path d="{d}"/></svg>')
    return (f'<a class="lockup" href="{home}" aria-label="Frankie API · Calendar" translate="no">{sig}'
            '<span class="lockup-api" aria-hidden="true">API</span><span class="lockup-rule" aria-hidden="true"></span>'
            '<span class="lockup-product" aria-hidden="true">Calendar</span></a>')


def _examples():
    """The two integrations the retired /docs page taught, as runnable copies against the public API."""
    js = (f"const res = await fetch('{API}/api/v1/calendar/today?timezone=Asia/Shanghai');\n"
          "if (!res.ok) throw new Error((await res.json()).error.code);\n"
          "const { date, imageUrl, attribution } = await res.json();\n"
          "// 渲染 imageUrl，保留 attribution；图片可能 404，准备占位。")
    embed = (f'<img src="{API}/api/v1/calendar/today/image?timezone=Asia%2FShanghai"\n'
             '     alt="今日单向历">\n<p>日历内容与图片归 OWSPACE（单向空间）所有。</p>')
    return html.escape(js, quote=False), html.escape(embed, quote=False)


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
        js_example, html_example = _examples()
        title = '单向历 REST API'
        desc = '按日期返回单向历的图片链接与元数据。只读，免密钥，可跨域调用。'
        body = f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OWSPACE Archive · 电子版单向历</title><meta name="description" content="电子版单向历 REST API：{desc}非官方社区项目。">
<meta name="theme-color" content="#000">
<link rel="canonical" href="{BASE}">
<meta property="og:title" content="OWSPACE Archive · 电子版单向历"><meta property="og:description" content="电子版单向历 REST API：{desc}非官方社区项目。"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}"><meta property="og:image" content="{BASE}media/preview.png"><meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="{API}"><link rel="stylesheet" href="{pre}landing.css?v={csshash}">
<script src="{pre}console.js?v={jshash}" defer></script></head>
<body><a class="skip" href="#console">跳至 API 控制台</a>
<header class="masthead"><div class="mast-row">{lockup(pre)}<nav aria-label="主导航"><a href="{API}/preview">档案阅读器</a><a href="#integrate">接入示例</a><a href="{REPO}" translate="no">GitHub</a></nav></div></header>
<main id="main">
<section class="hero" aria-labelledby="title">
<div class="leaves" aria-hidden="true"><div class="sheet">{_leaves(pre)}</div></div>
<div class="hero-copy">
<div class="title"><p class="brand" translate="no">OWSPACE Archive</p><h1 id="title">电子版单向历<br><span translate="no">REST API</span></h1></div>
<div class="hero-cta"><a class="cta primary" href="#console">API 控制台</a><a class="cta" href="{API}/preview">档案阅读器 ↗</a></div>
</div>
</section>

<section class="console" id="console" aria-labelledby="console-title" data-api="{API}">
<div class="console-head"><h2 id="console-title">API 控制台</h2><p>{desc} 选择文字端点可查询宜忌、摘抄、作者与出处。</p></div>
<div class="console-grid">
<form class="req" id="req" novalidate>
<fieldset class="endpoints"><legend class="sr">端点</legend>
<label><input type="radio" name="ep" value="date" checked><code translate="no">/api/v1/calendar/<i>{{date}}</i></code></label>
<label><input type="radio" name="ep" value="today"><code translate="no">/api/v1/calendar/today</code></label>
<label><input type="radio" name="ep" value="image"><code translate="no">/api/v1/calendar/<i>{{date}}</i>/image</code></label>
<label><input type="radio" name="ep" value="text"><code translate="no">/api/v1/calendar/<i>{{date}}</i>/text</code></label>
<label><input type="radio" name="ep" value="health"><code translate="no">/health</code></label>
</fieldset>
<div class="params">
<label class="field" data-for="date image text"><span>date <small>YYYY-MM-DD</small></span><input id="date" name="date" value="2025-01-01" autocomplete="off" spellcheck="false" inputmode="numeric"></label>
<label class="field" data-for="today"><span>timezone <small>IANA</small></span><input id="tz" name="timezone" value="Asia/Shanghai" list="tzs" autocomplete="off" spellcheck="false"></label>
<datalist id="tzs"><option value="Asia/Shanghai"><option value="Australia/Melbourne"><option value="Europe/London"><option value="America/New_York"><option value="UTC"></datalist>
<div class="presets" role="group" aria-label="示例请求"><span aria-hidden="true">试试</span><button type="button" data-preset="date:2025-01-01">2025-01-01</button><button type="button" data-preset="text:2022-05-13">摘抄示例</button><button type="button" data-preset="today:Australia/Melbourne">墨尔本今天</button><button type="button" data-preset="date:2026-02-30">错误日期</button><button type="button" data-preset="today:Mars/Base">错误时区</button></div>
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

<section class="integrate" id="integrate" aria-labelledby="integrate-title">
<div class="integrate-head"><h2 id="integrate-title">接入示例</h2><p>前端可直接调用。JSON 交给你的界面排版，<code translate="no">/image</code> 可直接嵌入。自部署需 Node.js 22+，执行 <code translate="no">npm start</code>，并替换下方的域名。</p></div>
<div class="snippets">
<figure><figcaption>JavaScript</figcaption><pre translate="no"><code>{js_example}</code></pre></figure>
<figure><figcaption>HTML</figcaption><pre translate="no"><code>{html_example}</code></pre></figure>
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


if __name__ == '__main__' and sys.argv[1:2] == ['--leaves']:
    make_leaves(sys.argv[2], Path(__file__).parent / 'assets')
