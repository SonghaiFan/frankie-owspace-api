# OWSPACE Archive introduction

Reading this as: an editorial introduction for calendar readers and developers, with a quiet paper-and-ink language, using native CSS and system serif typography.

Design variance 6, motion intensity 1, visual density 3. Existing Python build retained. No new runtime libraries, fonts or external scripts.

## Why a separate introduction exists

The viewer already explains itself. The introduction earns its place by tracing the bookshop, almanac and editorial context of 单向历, then explaining exactly what this unofficial software does with calendar dates and image links. `RESEARCH.md` records the claim evidence, inference boundaries and unknowns. Retain Pages for this role; send direct use and API integration to the actual viewer and docs.

## Composition

- One authentic viewer capture, at the beginning. It is a real dated example, not live coverage evidence. Existing GIF is retained as an asset but intentionally unused; another visual would repeat the viewer.
- A large serif headline, open margins and a broad image establish the calendar's paper scale. No simulated calendar, date picker or decorative product controls.
- An asymmetric reading section connects publisher-attributed bookshop history and 宜忌 practice. This is followed by an explicitly dated 2023 editorial example, rather than timeless claims about all editions.
- A three-step ordered flow explains the actual date → image metadata → consuming app boundary. It states the default API timezone and the difference between valid metadata and unverified image availability.
- A separate archive paragraph explains download manifests/checksums, avoiding a false claim that the API hosts or verifies an entire archive.
- Official sources sit next to their claims. Credits retain unofficial/community/non-profit status and original calendar ownership; no endorsement or permission is claimed.

The shared Frankie footer, EN and Chinese routes, direct App/docs links and source links remain. Canonical, alternate-language, description and social metadata are emitted for both routes. Hash anchors are available at culture, editorial, integration, archive and sources. Assets remain local, content stays available without JavaScript. No timed motion; smooth anchor navigation falls back to instant under reduced motion. Light/dark tokens are supplied.

## Verification, 2026-12-02

Offline build passed with `python3 site/build.py --footer /Users/songhaifan/Developer/SonghaiFan/assets/footers/frankie.html` from repo root. Local review: http://127.0.0.1:8366/?review=story .

Ego-browser with cache disabled: EN/ZH at 1440, 390 and 320 pixels; document width matched viewport, no broken images, exactly one main-content image; canonical URLs correct. Full-page screenshots inspected for EN1440, EN390, ZH320, ZH1440 and dark ZH1440. A narrow Chinese case heading was tightened after inspection to avoid a one-character final line. Skip link keyboard focus showed solid visible outline. Reduced-motion emulation returned `scroll-behavior: auto`; local anchor targets all existed. No app behavior changed, so no app tests added. No production deployment or live service reliability/performance assertion.

Limitations: source links were verified through primary web research, not a complete network availability audit. No archive coverage scan, rights audit or e-ink hardware test. Calendar screenshot is an existing approved asset; provenance remains in ASSET-INVENTORY.md and GUIDE.md.

## 最新语言决定

用户明确要求「单向历中文就好」。介绍页现仅维护中文：根路由与原 `/zh/` 均呈现同一中文内容，canonical 统一指向根路由，移除语言切换及英文营销文案。保留 OWSPACE Archive 品牌、技术标识、原始出处及归属信息。首屏打开日历／接入文档链接点击区域不低于 44px。

最终复核：根路径与旧 `/zh/` 在 1440／390／320px 下均为 zh-CN，无语言切换，canonical 均为中文根路径；正文仅一张真实阅读器图片，无横向溢出或损坏图片。首屏两链接高度桌面 46.25px、手机 44px。8366 独立预览服务在复核后停止，后续使用主 review hub。

标题微调：手机宽度（≤480px）按「一个日期，／一页阅读。」两句分行，短语不拆开；1440px 保持同一行。390／320／1440px 在主 review hub 复核，无溢出、图片损坏，点击区域与 focus 样式保留。

## 极简重设计（2026-12-03）

Design read：为开发者和单向历读者重新设计 API 介绍页，语言克制、少即是多，沿用原生 CSS、系统无衬线加等宽字体，只用一个强调色。Dials：variance 4，motion 2，density 3。依据 `design-taste-frontend`（taste-skill）的 redesign 审计和 pre-flight，以及 `web-design-guidelines`（Vercel Web Interface Guidelines）。

- 保留：品牌字标 OWSPACE Archive、原绿色强调色、控制台全部能力（4 个端点、date/timezone、示例与错误示例、状态码/耗时/Content-Type/跨域、JSON 与图片预览、复制 curl）、`#console`/`#sources`/`#main` 锚点、canonical/OG、`/zh/` 旧路由、共享 Frankie 页脚（Made by Songhai Fan，链接 GitHub）。`console.js` 未改。
- 去掉：控制台外框与深色代码面板、四张入口卡片、页面底部重复的「OWSPACE Archive / 项目源码」行、「端点」可见标签、说明区分隔线、衬线标题和破折号。
- 层次：标题 + 一句说明 → 控制台（请求列无框，响应是页面唯一的填色面）→ 档案阅读器（真实截图 + 一个入口）→ 小字说明（图片可用性、OpenAPI、本地归档、非官方归属与支持官方单向历）。
- 统一 6px 圆角；浅色与深色两套 token，文字对比度 ≥ 4.5:1；无动效，仅颜色过渡，并遵从 reduced-motion。

## 印刷台面首屏（2026-12-03）

Design read：保留极简控制台正文，首屏改为「黑色台面 + 斜向错落的真实单向历日页」，标题与入口直接压在台面上，不用浮动容器。只借参考图的构图与印刷感，不使用参考图本身、官方标志、人物或角标。Dials：variance 6，motion 1，density 3。

- 日页由 `landing.py` 的 `_leaves()` 生成：8 列 × 5 行，跳格露出黑底，偶数列错位，整体旋转 -30° 并在边缘自然裁切。图片是 2025 年固定的 34 天，与 API 返回的 `imageUrl` 同一个 wsrv.nl 代理，缩到 420px 宽 WebP（共约 390 KB）；2026-12-03 全部验证为 200。仓库不提交日历图片；若某天失效，`onerror` 让该页隐藏，露出黑底。装饰用途，`aria-hidden`，`alt=""`。内容归属沿用正文说明「日历内容与图片归单向空间所有，图片经 wsrv.nl 代理」。
- 标题「单向历 REST API」与两个入口（API 控制台 → `#console`；档案阅读器 ↗）位于首屏左下，靠底部与左侧的黑色渐变保证可读；窄屏渐变更高，日页上移。金色只用于副标题和主按钮（`#c4ab6f`，按钮文字对比约 9:1）。纸张圆角 2px，控件 6px。
- 首屏高度 `clamp(560px, 100svh - 96px, 940px)`，浅色正文的「API 控制台」标题在下沿切入；首屏在浅色和深色模式下都是同一块黑台面。首屏内焦点框为金色。
- 缩放：≤900px 日页 0.8 倍，≤560px 0.6 倍；≤350px 时导航换行，两个 CTA 纵向排列。

## 黑白、零圆角（2026-12-03）

用户要求「black and white only, no rounded corner」。全页只用黑、白与中性灰（r=g=b），去掉金色、绿色强调与彩色状态；首屏日页、控制台返回图片、档案阅读器截图均 `grayscale(1)`。`*{border-radius:0}`，单选框改为方形自绘（`appearance:none`，选中为内嵌实心方块）。

- 状态不依赖色相：成功「✓ 200 OK」；4xx 为描边框「! 400 Bad Request」；5xx／网络错误为反白实心块「✕ 网络错误」；请求中为灰色常规字重。复制成功保留「已复制 ✓」文字。
- 焦点：正文为 2px 墨色实线外框，首屏和导航内为 2px 白色实线；输入框聚焦时边框变为墨色。选区为墨底反色。
- 首屏仍是同一块黑台面与原有日历拼贴、左下标题和两个入口；主按钮白底黑字，次按钮半透明白描边。
- 共享 Frankie 页脚横幅按用户要求保持原样（彩色、圆角图标），不在本页覆盖其样式。
- 复核：320／390／1440px × 浅色／深色，逐个可见元素及 ::before/::after 检查颜色（含渐变、阴影、描边、装饰线）与四角圆角，页脚外零有彩色、零圆角，无横向溢出、无损坏图片。线上 API 当时返回 Vercel `DEPLOYMENT_NOT_FOUND`，控制台显示网络错误；成功／4xx 状态改用本地 `node src/server.js` 验证。

## 特殊日子拼贴（2026-12-03）

用户反馈手机首屏中间是一大块黑。根因有两层：

- 图片加载：34 张日页全部外链 wsrv.nl → img.owspace.com（http 源），任何一张失败就由 `onerror` 设为 `visibility:hidden`，直接露出黑底；网络慢或该代理不可达时（禁用外网复现：0/34 加载），整块首屏只剩黑色。
- CSS 构图：8×5 网格每 7 格故意留空、每 5 张压暗到 42%，56px 宽缝，旋转中心在 50%/34%，再叠一层从底部到 74% 高度的黑色渐变；即使全部加载，手机可视中心点也落在列缝里（命中测试只有 `.hero`）。

改法：从本地档案挑 12 个特殊日子（每种版式一张，含用户举例的 2022 人物页），生成灰度缩略图随 Pages 发布（清单与日期见 ASSET-INVENTORY.md，名单在 `landing.py` 的 `LEAVES`）。3 列 × 4 行无空格，中列下移半张，使第 6 张（王小波 05/13）正好位于台面中心；手机 `--x:50%;--y:38%` 把它放在标题上方的可视中心，桌面 `--x:63%` 让日页占右侧、标题压在左侧渐变上。去掉 `onerror` 隐藏、`dim` 压暗和 wsrv.nl preconnect；底部渐变收窄到 50–54%。叶宽：桌面 248px，≤900px 200px，≤560px `clamp(124px,40vw,168px)`；≤350px 导航换行时顶部渐变加长到 92px。次按钮底色提高到 80% 黑以保证压在白纸上时的对比度。

复核（禁用全部外部网络，仅 127.0.0.1）：320／390／768／1440px 12/12 日页加载，几何命中测试中心点均为 2022-05-13，无横向溢出。外网禁用时共享 Frankie 页脚的 raw.githubusercontent 图标无法加载，属共享页脚本身，未改动。控制台对本地 `node src/server.js` 返回 200 与 400 正常；线上 API 仍为 Vercel `DEPLOYMENT_NOT_FOUND`（只报告，未改部署）。

追加「无限滚动」（用户要求）：三列日页持续循环漂移，外侧两列向上、中列向下，90 秒走完一组（手机约 11px/s，桌面约 17px/s）。每列把自己的 4 张重复 3 遍（36 个 img，仍只请求 12 个文件），从 +P/2 移到 −P/2（P = 一组的高度），所以任何时刻列都盖过台面两端。第一帧与 `prefers-reduced-motion: reduce` 下的静止状态相同，都是 2022-05-13 居中。复核：拦截外网，320／390／768 px 抽 8 个相位，24px 网格内无黑洞（覆盖 83–88%，其余是列缝）；1440px 留黑的只有标题所在的左侧台面，各相位一致。


## 品牌层级（2026-12-03 修订）

主品牌保持 **OWSPACE Archive**：字标、图标、README 主标题、档案阅读器与 API 文档、服务 JSON `name`、OpenAPI 元数据都用这个名字，Frankie 系列页脚与作品标识不变。「电子版单向历」只作访客描述，出现在 GitHub Pages 首屏主标题（下接 REST API）、meta/OG 描述，以及页面 title / OG title「OWSPACE Archive · 电子版单向历」。不使用「Frankie OWSPACE」等新组合字样。
