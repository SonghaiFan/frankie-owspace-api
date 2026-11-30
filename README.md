# 单向历归档

<p align="center"><b>通过只读日历 API 与归档工具，将单向历接入自己的应用。</b></p>

<p align="center"><a href="https://songhaifan.github.io/frankie-owspace-api/zh/">项目介绍</a> · <a href="https://owspace-api.songhai.site/docs">API 文档</a></p>

这是由社区爱好者维护的非盈利、非官方项目，请支持[官方单向历 · OWSPACE](https://www.owspace.com/calendar.html)。

## 本地运行

需要 Node.js 22+，无需安装依赖：

```sh
npm start
```

默认地址为 `http://127.0.0.1:3000`，可通过 `PORT` 和 `HOST` 配置。容器或外部访问时可设置 `HOST=0.0.0.0`。其他应用接入时，将示例地址替换为你部署的服务地址。

打开 `http://127.0.0.1:3000/docs` 查看开发者介绍页，可选日期试请求，并复制 JavaScript、HTML 或 cURL 接入代码。

## 接入自己的 app

可以直接使用公共 API：`https://owspace-api.songhai.site`，无需自行部署。以下代码使用公共服务地址。

获取某一天的日历：

```js
const apiBase = 'https://owspace-api.songhai.site';
const response = await fetch(`${apiBase}/api/v1/calendar/2026-11-26`);
if (!response.ok) throw new Error(`Calendar request failed: ${response.status}`);
const calendar = await response.json();

// 将 calendar.imageUrl 用作图片 src，并展示 calendar.attribution。
// 图片加载失败需单独处理，元数据返回成功不代表上游图片存在。
```

也可以直接嵌入今日图片：

```html
<img
  src="https://owspace-api.songhai.site/api/v1/calendar/today/image?timezone=Asia%2FShanghai"
  alt="今日单向历"
/>
<p>日历内容与图片归 OWSPACE（单向空间）所有。</p>
```

接口允许跨域读取，当前实现无需 API key。今日默认使用 `Asia/Shanghai`，可通过 `timezone` 指定其他 IANA 时区。

## 接口

| 路径 | 用途 |
| --- | --- |
| `/` | API 索引 |
| `/api/v1/calendar/today` | 今日日期元数据与图片链接 |
| `/api/v1/calendar/YYYY-MM-DD` | 指定日期元数据与图片链接 |
| `/api/v1/calendar/today/image` | 跳转到今日图片 |
| `/api/v1/calendar/YYYY-MM-DD/image` | 跳转到指定日期图片 |
| `/openapi.json` | OpenAPI 接口约定 |
| `/docs` | 开发者介绍、试请求与接入示例 |
| `/preview` | 使用 API 的日历展示示例 |
| `/health` | 服务健康状态 |

无效日期或时区返回 HTTP 400 及 `error` 对象，未知路由返回 404，不支持的方法返回 405。GET 接口同时支持 HEAD，OPTIONS 支持浏览器预检请求。

```sh
curl http://127.0.0.1:3000/api/v1/calendar/2026-11-05
curl 'http://127.0.0.1:3000/api/v1/calendar/today?timezone=Australia%2FMelbourne'
```

元数据响应示例：

```json
{
  "date": "2026-11-05",
  "year": 2026,
  "month": 11,
  "day": 5,
  "sourceUrl": "http://img.owspace.com/Public/uploads/Download/2026/1105.jpg",
  "imageUrl": "https://wsrv.nl/?url=http%3A%2F%2Fimg.owspace.com%2FPublic%2Fuploads%2FDownload%2F2026%2F1105.jpg&output=webp&q=85",
  "attribution": "Calendar content and images belong to OWSPACE (单向空间).",
  "availability": "unverified"
}
```

接口只生成远程链接，不验证上游图片是否存在，也不提供 OCR、语录文字提取或内容数据库。响应中的 `availability` 为 `unverified`；图片接口通过 302 跳转至 wsrv.nl。不存在或尚未发布的日期可能无法加载图片。

## 日历预览

`/preview` 根据窗口可用宽高等比缩放，完整显示图片，支持桌面、手机与横屏。普通模式保留纸页动画、阴影与最初的长金属装订环。日期栏默认隐藏，鼠标移到底部显示；触屏轻点底部把手或页面中间显示/隐藏，墨水屏和手机可轻点左右区域切换日期。点击“墨水屏模式”，或直接访问 `/preview?mode=eink`，可使用高对比、灰度、无阴影、无装订装饰及无动画的简洁布局。可通过 `?date=2026-11-26&mode=eink` 分享指定日期和模式。

预览无需外部 JavaScript 与字体依赖，图片仍依赖外部代理。不同墨水屏设备的浏览器与刷新效果需实机确认。

## 按年归档

```sh
python3 scripts/fetch-calendar.py --from-year 2017 --to-year 2026 --workers 16
```

工具将图片保存到 `data/images/<年份>/`，复用已有 JPEG，并为每年生成包含来源、状态、大小与 SHA-256 的 `manifest.json`。默认年份范围为 2017–2026，默认并发为 16（`--workers` 可设为 1 到 64）；下载文件不纳入 Git。

归档是独立的本地工作流；当前 API 继续返回远程图片链接，不提供本地归档文件的访问接口。

## 开发

```sh
npm test
npm run dev
```

## 来源

这是由社区爱好者维护的非盈利、非官方接入工具。请支持 [单向空间官方单向历](https://www.owspace.com/calendar.html)。单向历内容与图片归 **OWSPACE（单向空间）** 所有；图片代理由 **wsrv.nl** 提供。

---

<!-- series-footer:start -->

<p align="center">
<a href="https://github.com/SonghaiFan/frankie-dictionary"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary.svg" width="32" height="32" alt="Blue Dictionary" title="Blue Dictionary" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-mbti"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti.svg" width="32" height="32" alt="Frankie MBTI" title="Frankie MBTI" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-cards"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards.svg" width="32" height="32" alt="Frankie Cards" title="Frankie Cards" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-onitama"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama.svg" width="32" height="32" alt="Frankie Onitama" title="Frankie Onitama" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot.svg" width="32" height="32" alt="Frankie Tarot" title="Frankie Tarot" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-owspace-api"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge.svg" width="32" height="32" alt="OWSPACE Archive" title="OWSPACE Archive · API" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-poker"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker.svg" width="32" height="32" alt="Frankie Poker" title="Frankie Poker" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-werewolf"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf.svg" width="32" height="32" alt="Werewolf Local" title="Werewolf Local" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-guitar"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar.svg" width="32" height="32" alt="Frankie Guitar" title="Frankie Guitar" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-generative-art"><picture data-monochrome="frankie-generative-art"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art-dark.svg"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art.svg" width="32" height="32" alt="Frankie Generative Art Gallery" title="Frankie Generative Art Gallery" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-brain"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain.svg" width="32" height="32" alt="Frankie Brain" title="Frankie Brain" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-list"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list.svg" width="32" height="32" alt="Frank’s Life List" title="Frank’s Life List" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-stocks"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks.svg" width="32" height="32" alt="Frankie Stocks" title="Frankie Stocks" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot-api"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api.svg" width="32" height="32" alt="Frankie Tarot API" title="Frankie Tarot · API" /></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-goal"><picture data-monochrome="frankie-goal"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal-dark.svg"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal.svg" width="32" height="32" alt="Frankie Goal" title="Frankie Goal" /></picture></a>
</p>

<p align="center"><sub>Frankie series · Made by <a href="https://github.com/SonghaiFan">Songhai Fan</a></sub></p>

<!-- series-footer:end -->

<p align="right"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/brand/signature-dark.svg"><img src=".github/brand/signature-light.svg" width="90" alt="Frankie"></picture></p>
