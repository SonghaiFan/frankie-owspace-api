# -*- coding: utf-8 -*-
"""Chinese cultural and technical introduction; application remains separate."""
from pathlib import Path
import hashlib, html, re, shutil
BASE = 'https://songhaifan.github.io/frankie-owspace-api/'
REPO = 'https://github.com/SonghaiFan/frankie-owspace-api'
OFFICIAL = 'https://www.owspace.com/calendar.html'
HISTORY = 'https://www.owspace.com/mindex.html'
EDITION = 'https://static.owspace.com/wap/298667.html'
APPLE = 'https://apps.apple.com/cn/app/%E5%8D%95%E5%90%91%E5%8E%86/id1140390095'

def redesign(repo, out):
    shutil.copy(repo / 'site/landing.css', out / 'landing.css')
    for f in (repo / 'site/assets').glob('*'):
        if f.is_file():
            shutil.copy(f, out / 'media' / f.name)
    csshash = hashlib.sha256((repo / 'site/landing.css').read_bytes()).hexdigest()[:10]
    for legacy_zh in [False, True]:
        zh = True
        path = out / 'zh/index.html' if legacy_zh else out / 'index.html'
        old = path.read_text()
        pre = '../' if legacy_zh else './'
        shared = re.search('<nav class="family".*?</nav>', old, re.S).group(0)

        def a(url, label):
            return f'<a href="{url}">{label}</a>'
        title = '一个日期，一页阅读。'
        desc = '从单向历的阅读文化，到一张日历图片如何被软件寻址。'
        canonical = BASE
        body = f'''<!doctype html>\n<html lang="{('zh-CN' if zh else 'en')}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>OWSPACE Archive · {title}</title><meta name="description" content="{desc}">\n<link rel="canonical" href="{canonical}">\n<meta property="og:title" content="OWSPACE Archive · {title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}media/preview.png"><meta name="twitter:card" content="summary_large_image"><link rel="stylesheet" href="{pre}landing.css?v={csshash}"></head>\n<body><a class="skip" href="#main">{'跳至正文'}</a>\n<header class="masthead"><a class="brand" href="{pre}">OWSPACE Archive</a><nav aria-label="{'主导航'}">{a('https://owspace-api.songhai.site/docs', 'API 文档')} {a(REPO, 'GitHub')}</nav></header>\n<main id="main"><section class="opening" aria-labelledby="title"><div class="opening-copy"><p class="eyebrow">{'一个社区日历项目'}</p><h1 id="title"><span>一个日期，</span><span>一页阅读。</span></h1><p class="deck">{desc}</p><div class="actions">{a('https://owspace-api.songhai.site/preview', '打开日历 ↗')}{a('https://owspace-api.songhai.site/docs', '接入文档 ↗')}</div></div>\n<figure class="hero-image"><img src="{pre}media/preview.png" width="1200" height="1000" alt="{'真实 OWSPACE Archive 阅读器，显示 2026 年 11 月 26 日的单向历。'}" fetchpriority="high"><figcaption>{'真实日历阅读器。日历内容与图片归单向空间所有。'}</figcaption></figure></section>\n<section class="essay" id="culture"><p class="section-label">{'日期背后的阅读'}</p><h2>{'日历，也是一种<br>阅读的节奏。'}</h2><div class="essay-body"><p class="lead">{'一天可以记下一项安排，也可以留住一句想要记住的话。'}</p><p>{'单向空间的官方介绍，将起点追溯到 2005 年创办的北京「单向街图书馆」，名字来自本雅明的《单向街》。此后，书店的文化实践延伸到出版、沙龙与设计。'}</p><p>{'单向历把这样的阅读缩小到一天的尺度。出品方将它描述为文学选句与旧黄历「宜／忌」仪式的相遇：在每日的时间里，留一个与文字相处的位置。'}</p><p class="source">{'出品方资料：'} {a(HISTORY, '单向空间介绍')} · {a(APPLE, '单向历产品介绍')}</p></div></section>\n<section class="editorial" id="editorial"><div class="editorial-title"><span class="edition">2023</span><h2>{'读者，也进入<br>日历的这一页。'}</h2></div><div class="editorial-body"><p>{'在 2023 年黑金历的编辑实践中，单向历收集读者的问题，选取五十多个放进日历，并以每月的活动邀请，将各自的日常连接起来。'}</p><p>{'这个具体版本，让我们看到日历也可以成为一种编辑对话：日期给文字一个位置，读者则带来属于自己的时刻。'}</p><p class="source">{a(EDITION, '阅读出品方 2022 年的介绍 ↗')}</p></div></section>\n<section class="technology" id="integration"><p class="section-label">{'一页背后的软件'}</p><h2>{'当日期成为地址。'}</h2><p class="tech-intro">{'这个社区项目为已有的日历图片加上一层轻量的技术接口，阅读内容仍留在原始页面中。'}</p>\n<ol class="flow"><li><strong>YYYY-MM-DD</strong><p>{'校验真实的公历日期。「今天」使用 IANA 时区，API 默认 Asia/Shanghai。'}</p></li><li><strong>{'图片元数据'}</strong><p>{'生成原图地址、wsrv.nl WebP 图片链接与归属说明，不提取文字，也不建立语录数据库。'}</p></li><li><strong>{'你的应用'}</strong><p>{'读取 JSON，或跟随图片重定向。排版与图片加载失败由应用处理。'}</p></li></ol>\n<div class="technical-note"><p><strong>{'日期有效，不代表图片可用。'}</strong> {'元数据生成过程不请求上游图片，响应明确标注 availability: unverified。缺失或未来的日期可能在图片服务处加载失败。'}</p><p class="source">{a(REPO + '/blob/main/src/calendar.js', '日期与链接实现')} · {a('https://owspace-api.songhai.site/openapi.json', 'OpenAPI 规范')}</p></div></section>\n<section class="archive" id="archive"><h2>{'把一页留下来，<br>是另一件事。'}</h2><div><p>{'API 返回远程链接。独立的本地归档脚本按年份下载原图，复用已有 JPEG，并在清单中记录状态、字节数与 SHA-256 校验值。API 不提供这些本地文件。'}</p><p>{'链接说明去哪里寻找，清单记录实际留下了什么。重新打开某一天时，这个区别很重要。'}</p>{a(REPO + '#archive-multiple-years', '阅读归档方式 ↗')}</div></section>\n<section class="credits" id="sources"><h2>{'日历，属于它的创作者。'}</h2><p>{'OWSPACE Archive 是非官方、非营利的社区项目。日历内容与图片归单向空间所有，图片代理服务由 wsrv.nl 提供。'}</p><p>{a(OFFICIAL, '支持官方单向历 ↗')}</p><p class="source">{'文化背景依据出品方的历史与版本介绍；关于纸张、阅读与软件的联系，是本项目的理解。'}</p></section></main>\n<footer><span>OWSPACE Archive</span>{a(REPO, '项目源码 ↗')}</footer>{shared}\n</body></html>'''
        path.write_text(body)
