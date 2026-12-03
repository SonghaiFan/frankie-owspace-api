# OWSPACE Archive landing maintenance

Build independently with `python3 site/build.py --footer /path/to/shared/frankie.html`. The live calendar service remains separate.


## Product-led landing composition (2026-12-02)

`landing.json` owns the bilingual hero claim, primary action, visual sources, palette and three value chapters. `landing.css` owns the composition; `landing.py` runs after the existing source-derived build. The original rules, integration details and run instructions remain inside a supplementary disclosure, with existing anchor IDs preserved. Keep both languages current.

See `ASSET-INVENTORY.md` for real screenshots, approved icons, visual-hammer choices and recording provenance. New `assets/demo-recorded.gif` files are actual browser interactions, sampled/retimed; Poker retains its previous genuine gameplay recording. Playback is opt-in and closing removes the motion image. Never create fake gameplay by animating still captures.

The rendered styles/scripts use content hashes to avoid stale deployment caches. Verify the main action, guide anchor opening, GIF open/close, source-derived controls, EN/Chinese, image load and 390px layout. Stocks/OWSPACE follow system theme; paper Onitama and fixed dark Poker/Werewolf/Tarot API retain their established product identity. No runtime application code or environment files are changed by the landing build.

## Cultural/editorial revision

The current introduction is composed by `landing.py` and `landing.css`. It intentionally uses only one viewer still; the genuine recording remains an approved asset, rather than a second tour of the same UI. The content and primary-source boundaries are recorded in RESEARCH.md, and design/verification in DESIGN.md. Review at `http://127.0.0.1:8366/?review=story` while the local server runs. Build from repository root so the default `_site` resolves here.

## 最新语言决定

用户明确要求「单向历中文就好」。介绍页现仅维护中文：根路由与原 `/zh/` 均呈现同一中文内容，canonical 统一指向根路由，移除语言切换及英文营销文案。保留 OWSPACE Archive 品牌、技术标识、原始出处及归属信息。首屏打开日历／接入文档链接点击区域不低于 44px。

最终复核：根路径与旧 `/zh/` 在 1440／390／320px 下均为 zh-CN，无语言切换，canonical 均为中文根路径；正文仅一张真实阅读器图片，无横向溢出或损坏图片。首屏两链接高度桌面 46.25px、手机 44px。8366 独立预览服务在复核后停止，后续使用主 review hub。

## API 控制台首屏（2026-12-03）

介绍页精简为「首屏即 API」：`landing.py` 输出单页中文结构，`console.js`（无依赖，内容哈希缓存）在浏览器内直接调用线上 `https://owspace-api.songhai.site`，可选端点（指定日期／today+时区／图片重定向／health）、预设错误示例、显示状态码、耗时、Content-Type、跨域结果、JSON 与图片预览，并复制 curl（剪贴板 API 800ms 超时后回退 `execCommand`）。文化长文已移除，归属、非官方声明与「日期有效 ≠ 图片可用」保留；档案阅读器 `/preview` 仍是独立实际 app，作为首个入口卡片与导航链接。

本地验证：1280px 与 390px 无横向溢出；200、400（错误日期／错误时区）、302→200 图片、health、未来日期图片 404 回退、跨域失败（指向无 CORS 主机）均渲染正确；复制 curl 成功。

## 极简重设计（2026-12-03）

`landing.py` 只调整结构与文案，`landing.css` 重写为无卡片、弱分隔的版式；`console.js` 不变。设计说明见 DESIGN.md 末节。本地预览需先构建再套用共享页脚：`python3 site/build.py --footer <frankie.html>`，再运行 SonghaiFan 仓库的 `scripts/pages_footer.py --series frankie --site-root _site`。


## 品牌层级（2026-12-03 修订）

主品牌保持 **OWSPACE Archive**：字标、图标、README 主标题、档案阅读器与 API 文档、服务 JSON `name`、OpenAPI 元数据都用这个名字，Frankie 系列页脚与作品标识不变。「电子版单向历」只作访客描述，出现在 GitHub Pages 首屏主标题（下接 REST API）、meta/OG 描述，以及页面 title / OG title「OWSPACE Archive · 电子版单向历」。不使用「Frankie OWSPACE」等新组合字样。
