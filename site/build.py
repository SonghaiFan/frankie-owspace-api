# -*- coding: utf-8 -*-
"""Build the OWSPACE Archive integration introduction; no app data or archive files."""
from pathlib import Path
import argparse,html,shutil,json,base64
import os
from urllib.request import Request, urlopen

FOOTER_RAW = "https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/footers/frankie.html"
FOOTER_URL = "https://api.github.com/repos/SonghaiFan/SonghaiFan/contents/assets/footers/frankie.html"

def fetch_footer():
 """Raw CDN first (no API rate limit); authenticated contents API as fallback."""
 try:
  with urlopen(FOOTER_RAW,timeout=30) as response:return response.read().decode()
 except Exception:
  headers={'Authorization':f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get('GITHUB_TOKEN') else {}
  with urlopen(Request(FOOTER_URL,headers=headers),timeout=30) as response:return base64.b64decode(json.load(response)["content"]).decode()

def build(repo,out,footer_source=None):
 out.mkdir(parents=True,exist_ok=True);(out/'media').mkdir(exist_ok=True);shutil.copyfile(repo/'site/assets/preview.png',out/'media/preview.png');(out/'.nojekyll').touch();
 if footer_source:
  shared_footer=Path(footer_source).read_text()
 else:
  shared_footer=fetch_footer()
 if shared_footer.count('<!-- series-footer:start -->')!=1 or shared_footer.count('<!-- series-footer:end -->')!=1:
  raise ValueError('Invalid shared Frankie footer template')
 for lang in ['en','zh']:
  zh=lang=='zh';pre='../' if zh else './';dest=out/'zh' if zh else out;dest.mkdir(exist_ok=True)
  title='把单向历，带进你的应用。' if zh else 'A daily calendar, inside your app.'
  desc='按日期读取单向历的图片链接与元数据，接入仪表盘、日记或个人应用。' if zh else 'Read calendar image links and metadata by date. Integrate them into a dashboard, journal or personal app.'
  nav=shared_footer
  credit='非官方社区项目；标志与日历内容归单向空间所有。' if zh else 'Unofficial community project. Logo and calendar content belong to OWSPACE.'
  body=f'''<!doctype html><html lang="{'zh-CN' if zh else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OWSPACE Archive · Calendar API</title><meta name="description" content="{desc}"><style>*{{box-sizing:border-box}}body{{margin:0;background:#fafaf9;color:#242523;font:17px/1.7 -apple-system,BlinkMacSystemFont,Arial,sans-serif}}.shell{{max-width:1160px;margin:auto;padding:0 28px}}header,footer{{display:flex;align-items:center;justify-content:space-between;gap:20px;padding:25px 0;border-bottom:1px solid #deded5}}a{{color:inherit;text-underline-offset:5px}}nav{{display:flex;gap:20px}}.hero{{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center;padding:60px 0}}h1{{font:500 clamp(38px,5vw,64px)/1.2 Georgia,'Songti SC',serif;margin:0 0 25px}}p{{color:#62665b}}.hero img{{width:100%;border:1px solid #deded5}}section{{border-top:1px solid #deded5;padding:35px 0}}pre{{overflow:auto;background:#18281f;color:#e9f0e7;padding:24px;font-size:14px;line-height:1.7}}.family{{display:block;padding:30px 0;text-align:center}}.family p{{margin:0 0 16px}}.family p:first-of-type{{line-height:44px}}.family a{{display:inline-block;vertical-align:middle}}.family img{{display:block;width:32px;height:32px}}.family sub{{font-size:12px}}.credit{{font-size:12px;text-align:center}}@media(max-width:760px){{.hero{{grid-template-columns:1fr;gap:25px;padding:35px 0}}header{{flex-wrap:wrap}}nav{{font-size:14px}}}}</style></head><body><div class="shell"><header><strong>OWSPACE Archive</strong><nav><a href="https://owspace-api.songhai.site/docs">API docs</a><a href="https://github.com/SonghaiFan/frankie-owspace-api">GitHub</a><a href="{pre}">EN</a><a href="{pre}zh/">中文</a></nav></header><main><div class="hero"><div><h1>{title}</h1><p>{desc}</p><p><a href="https://owspace-api.songhai.site/docs">{'阅读集成文档' if zh else 'Integration guide'} ↗</a> · <a href="https://owspace-api.songhai.site/preview">{'查看日历' if zh else 'Calendar preview'} ↗</a></p></div><img src="{pre}media/preview.png" alt="OWSPACE Archive calendar preview"></div><section><h2>{'按日期读取' if zh else 'Fetch a date'}</h2><pre>const response = await fetch(
  'https://owspace-api.songhai.site/api/v1/calendar/today'
);
const calendar = await response.json();</pre><p>{'API 提供图片链接，由你的应用管理排版与展示。' if zh else 'The API provides image links. Your app owns layout and presentation.'}</p><a href="https://owspace-api.songhai.site/openapi.json">OpenAPI</a></section></main><footer><span>OWSPACE Archive</span><a href="https://github.com/SonghaiFan/frankie-owspace-api">Source</a></footer><nav class="family" aria-label="Frankie projects">{nav}</nav><p class="credit">{credit} <a href="https://www.owspace.com/mindex.html">OWSPACE</a></p></div></body></html>'''
  (dest/'index.html').write_text(body)
# Compose the public landing after source-derived demonstrations are built.
_original_build = build
def build(repo, out, *args, **kwargs):
    _original_build(repo, out, *args, **kwargs)
    from landing import redesign
    redesign(repo, out)

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--out',default='_site');parser.add_argument('--footer');args=parser.parse_args();build(Path(__file__).resolve().parents[1],Path(args.out).resolve(),args.footer)
