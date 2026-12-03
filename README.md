<h1 align="center">OWSPACE Archive</h1>

<p align="center"><b>只读、免密钥、允许跨域的单向历 API：按日期返回日历图片链接与元数据，接入你的仪表盘、日记或个人应用。</b></p>

<p align="center"><a href="https://owspace-api.songhai.site/docs">API 文档</a> · <a href="https://songhaifan.github.io/frankie-owspace-api/">在线 API 控制台</a> · <a href="https://owspace-api.songhai.site/preview">档案阅读器</a> · <a href="https://github.com/SonghaiFan/frankie-owspace-api/issues">Issues</a></p>

<p align="center"><img src="site/assets/preview.png" width="720" alt="单向历归档的档案阅读器界面，显示一页单向历"></p>

## 第一个请求

公共服务 `https://owspace-api.songhai.site` 接受匿名 `GET`，无需密钥，响应带 `Access-Control-Allow-Origin: *`，可直接在浏览器前端调用。

```sh
curl -s 'https://owspace-api.songhai.site/api/v1/calendar/2025-01-01'
```

返回 `date`、`sourceUrl`、`imageUrl`（wsrv.nl WebP 代理）与 `attribution`。`/api/v1/calendar/today?timezone=Asia/Shanghai` 按 IANA 时区取当天；`/api/v1/calendar/YYYY-MM-DD/image` 302 重定向到图片。无效日期或时区返回 `400 INVALID_INPUT`。元数据不请求上游，响应标注 `availability: "unverified"`——日期有效不代表图片已发布，缺失或未来日期可能在图片代理处 404。

[在线控制台试一试](https://songhaifan.github.io/frankie-owspace-api/) · [OpenAPI](https://owspace-api.songhai.site/openapi.json)

## 本地运行

前置要求：Node.js 22+（纯原生 ESM，零第三方 npm 依赖，无需安装依赖）；按年批量归档脚本需 Python 3。

可选环境变量：`PORT`（默认 `3000`）、`HOST`（默认 `127.0.0.1`，容器或外部访问时可设为 `0.0.0.0`）。

```sh
git clone https://github.com/SonghaiFan/frankie-owspace-api.git
cd frankie-owspace-api
npm start
```

默认监听 `http://127.0.0.1:3000`，访问 `/docs` 查看交互文档与接入示例，访问 `/preview` 查看日历预览（支持 `?mode=eink` 墨水屏模式）。也可直接使用公共只读服务：`https://owspace-api.songhai.site`。

### 查询文字

`GET /api/v1/calendar/YYYY-MM-DD/text` 从本机准备的 OCR 档案读取指定日期。先将清理版 `reading.jsonl` 导出，再启动服务：

```sh
node scripts/prepare-calendar-text.js /path/to/reading.jsonl
npm start
curl -s 'http://127.0.0.1:3000/api/v1/calendar/2022-05-13/text'
```

默认读取本地 `data/calendar-text.json`，也可用 `OWSPACE_TEXT_FILE` 指定其他导出文件。文件载入后在进程内复用，更换档案后重启服务。Git 排除本地档案；发布文字 API 时，从包含获准公开的 `data/calendar-text.json` 的发布目录执行 Vercel CLI 部署。Git 自动部署无法读取本地导出文件。

响应含 `date`、`motto`（宜忌）、`quote`、`author`、`source`、`imageUrl`、`attribution` 和 `review`。缺失或暂停使用的字段为 `null`。`review.dateStatus` 反映印面日期核对状态，`review.fields` 标明各字段是目视转录、OCR 候选或仍需复核。两次 OCR 一致也可能有误。

日期无效返回 `400 INVALID_INPUT`。该日无可用文字返回 `404 TEXT_NOT_FOUND`，印面日期冲突或不明确返回 `409 TEXT_DATE_UNCERTAIN`，实例缺少可读档案返回 `503 TEXT_UNAVAILABLE`。

## 技术栈与目录结构

基于 **Node.js 22** 原生 `http` 与 `node:test` 构建，提供 **OpenAPI** 契约、**Vercel Serverless** 适配与 **Python 3** 本地归档脚本。

- `src/` — 日历日期元数据构建（`calendar.js`）与原生 HTTP 服务（`server.js`）
- `api/` — Vercel Serverless 入口适配（`index.js`）
- `docs/` 与 `index.html` — `/docs` 开发者文档页与 `/preview` 日历展示页
- `openapi.json` — OpenAPI 接口规范，覆盖 `/api/v1/calendar/today`、`/api/v1/calendar/YYYY-MM-DD`、`/image`、`/text` 与 `/health`
- `scripts/` — 按年归档脚本（`fetch-calendar.py`，保存图片与 `manifest.json` 至本地 `data/images/`，不纳入 Git）
- `test/` — 基于 `node:test` 的接口自动化测试（`api.test.js`）

## 开发与测试

| 命令 | 说明 |
| --- | --- |
| `npm start` | 启动 HTTP 服务（`node src/server.js`） |
| `npm run dev` | 文件变更自动重启的开发模式（`node --watch src/server.js`） |
| `npm test` | 运行 `node --test` 接口测试套件 |
| `python3 scripts/fetch-calendar.py --from-year 2017 --to-year 2026 --workers 16` | 按年拉取历史图片并生成 `manifest.json`（并发范围 1–64） |

## 参与贡献

1. Fork 本仓库并从 `main` 创建功能或修复分支。
2. 修改接口或文档时同步更新 `openapi.json` 与 `test/api.test.js`，并运行 `npm test` 验证通过。
3. 提交 Pull Request，说明改动内容与测试结果。

## 许可证

本仓库暂未包含独立的开源许可证文件，为社区爱好者维护的非盈利、非官方接入工具。单向历内容与图片归 **OWSPACE（单向空间）** 所有，请支持[官方单向历](https://www.owspace.com/calendar.html)；图片代理由 **wsrv.nl** 提供。

---

<!-- series-footer:start -->

<p align="center">
<a href="https://github.com/SonghaiFan/frankie-dictionary"><picture data-monochrome="frankie-dictionary"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary.png" width="32" height="32" alt="Blue Dictionary" title="Blue Dictionary" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-mbti"><picture data-monochrome="frankie-mbti"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti.png" width="32" height="32" alt="Frankie MBTI" title="Frankie MBTI" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-cards"><picture data-monochrome="frankie-cards"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards.png" width="32" height="32" alt="Frankie Cards" title="Frankie Cards" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-onitama"><picture data-monochrome="frankie-onitama"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama.png" width="32" height="32" alt="Frankie Onitama" title="Frankie Onitama" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot"><picture data-monochrome="frankie-tarot"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot.png" width="32" height="32" alt="Frankie Tarot" title="Frankie Tarot" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-owspace-api"><picture data-monochrome="frankie-owspace-api"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge.png" width="32" height="32" alt="OWSPACE Archive" title="OWSPACE Archive · API" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-poker"><picture data-monochrome="frankie-poker"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker.png" width="32" height="32" alt="Frankie Poker" title="Frankie Poker" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-werewolf"><picture data-monochrome="frankie-werewolf"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf.png" width="32" height="32" alt="Werewolf Local" title="Werewolf Local" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-guitar"><picture data-monochrome="frankie-guitar"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar.png" width="32" height="32" alt="Frankie Guitar" title="Frankie Guitar" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-generative-art"><picture data-monochrome="frankie-generative-art"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art.png" width="32" height="32" alt="Frankie Generative Art Gallery" title="Frankie Generative Art Gallery" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-brain"><picture data-monochrome="frankie-brain"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain.png" width="32" height="32" alt="Frankie Brain" title="Frankie Brain" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-list"><picture data-monochrome="frankie-list"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list.png" width="32" height="32" alt="Frank’s Life List" title="Frank’s Life List" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-stocks"><picture data-monochrome="frankie-stocks"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks.png" width="32" height="32" alt="Frankie Stocks" title="Frankie Stocks" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot-api"><picture data-monochrome="frankie-tarot-api"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api.png" width="32" height="32" alt="Frankie Tarot API" title="Frankie Tarot · API" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-goal"><picture data-monochrome="frankie-goal"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal.png" width="32" height="32" alt="Frankie Goal" title="Frankie Goal" /></picture></a>
</p>

<p align="center"><sub>Frankie series · Made by <a href="https://github.com/SonghaiFan">Songhai Fan</a></sub></p>

<!-- series-footer:end -->

<p align="right"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/brand/signature-dark.svg"><img src=".github/brand/signature-light.svg" width="90" alt="Frankie"></picture></p>
