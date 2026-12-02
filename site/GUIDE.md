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
