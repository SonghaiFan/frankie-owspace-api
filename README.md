# OWSPACE Archive

<p align="center"><b>Bring 单向历 into your own app with a read-only calendar API and archive tools.</b></p>

<p align="center"><a href="https://songhaifan.github.io/frankie-owspace-api/">Introduction</a> · <a href="https://owspace-api.songhai.site/docs">API docs</a> · <a href="README.zh-CN.md">中文</a></p>

This is a non-profit, unofficial project maintained by community enthusiasts. Please support the [official OWSPACE calendar](https://www.owspace.com/calendar.html).

## Integrate into your app

Use the hosted API at `https://owspace-api.songhai.site` directly. The examples below use this public address; self-hosting with `npm start` is optional.

Fetch a date and use its image URL:

```js
const apiBase = 'https://owspace-api.songhai.site';
const response = await fetch(`${apiBase}/api/v1/calendar/2026-11-26`);
if (!response.ok) throw new Error(`Calendar request failed: ${response.status}`);
const calendar = await response.json();

// In your UI, use calendar.imageUrl as an image src and display calendar.attribution.
// Handle image load failure separately: metadata does not verify image availability.
```

Or embed today's image directly:

```html
<img
  src="https://owspace-api.songhai.site/api/v1/calendar/today/image?timezone=Asia%2FShanghai"
  alt="Today's 单向历 calendar page"
/>
<p>Calendar content and images belong to OWSPACE (单向空间).</p>
```

JSON endpoints allow cross-origin reads. No API key is required by this implementation. Use `/openapi.json` for the API contract and `/preview` for a working UI example.

Open `/docs` for the developer introduction, a date-request playground and copyable JavaScript, HTML and cURL examples.

## Calendar preview

`/preview` fits the whole calendar image to the available window width and height, including mobile and landscape layouts. Normal mode retains paper animations, shadows and the original long metal binding rings. Date controls are hidden until bottom hover; touch users can reveal them from the bottom handle or page center. Tap the left/right regions to navigate on e-ink and touch devices. Use `/preview?mode=eink` for a high-contrast, grayscale view without shadows, binding decorations or animation. A date can be shared with `?date=2026-11-26&mode=eink`. The preview has no external JavaScript or font dependencies; image loading still uses the external image proxy.

## API and archive

- **API:** date or timezone-aware today metadata, plus image redirects.
- **Archive tool:** download calendar images by year with resumable local files and per-year manifests. See [Archive multiple years](#archive-multiple-years).
- **Demo:** `/preview` shows one way to render the API response in a paper calendar UI.

The archive is a separate local workflow; the API currently returns remote image links and does not serve archived files.

## Run

Requires Node.js 22 or newer. No dependency installation or build is needed.

```sh
npm start
# Development with automatic restart:
npm run dev
# Tests:
npm test
```

Default address: `http://127.0.0.1:3000`. Set `PORT` and `HOST` to configure the listener.
For a container or external access, set `HOST=0.0.0.0`.

## Endpoints

| Method | Path | Result |
| --- | --- | --- |
| GET | `/` | API index |
| GET | `/docs` | Developer introduction and integration examples |
| GET | `/health` | Service health |
| GET | `/api/v1/calendar/today` | Today's calendar metadata |
| GET | `/api/v1/calendar/YYYY-MM-DD` | Date-specific calendar metadata |
| GET | `/api/v1/calendar/YYYY-MM-DD/image` | 302 redirect to image proxy |
| GET | `/api/v1/calendar/today/image` | 302 redirect to today's image |
| GET | `/openapi.json` | OpenAPI 3 specification |
| GET | `/preview` | Responsive calendar preview with e-ink mode |

“Today” defaults to `Asia/Shanghai`; use `?timezone=Australia/Melbourne` or another
IANA timezone to choose a different local date. Invalid dates and timezones return
HTTP 400 with an `error` object. Unknown routes return 404; unsupported methods
return 405. GET endpoints also support HEAD; OPTIONS supports browser preflight.
Public read-only responses allow cross-origin requests.

```sh
curl http://127.0.0.1:3000/api/v1/calendar/2026-11-05
curl 'http://127.0.0.1:3000/api/v1/calendar/today?timezone=Australia%2FMelbourne'
```

Example metadata:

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

This service generates links from the original application's URL pattern. It does
not fetch, store, or check upstream images. A successful metadata response does
not mean an image exists; missing or future pages may fail at the image provider.
Image routes redirect to wsrv.nl rather than streaming image bytes. No quotes,
OCR text, or calendar-content database are included.

## 中文文档

[查看中文接入指南、接口说明与归档方式](README.zh-CN.md)。

## Credits

Calendar content and images belong to **OWSPACE (单向空间)**.
Image proxy service is provided by **wsrv.nl**. This non-profit, unofficial project is maintained by community enthusiasts. Please support the [official OWSPACE calendar](https://www.owspace.com/calendar.html).

## Archive multiple years

```sh
python3 scripts/fetch-calendar.py
# Choose a different range or concurrency:
python3 scripts/fetch-calendar.py --from-year 2017 --to-year 2026 --workers 24
```

By default, downloads the past ten calendar years, 2017–2026, directly from OWSPACE
over HTTPS. Up to 16 dates download concurrently; set `--workers` from 1 to 64 to
change this. Valid local JPEGs are reused on reruns. Each year's `manifest.json`
records source URLs, status, byte count, and SHA-256 checksum. Missing pages are
recorded without saving error responses as images. Assets are excluded from Git and
remain OWSPACE's copyrighted content. The API continues to return remote image links.

---

<!-- series-footer:start -->

<p align="center">
<a href="https://songhaifan.github.io/frankie-dictionary/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary.svg" width="32" height="32" alt="Blue Dictionary" title="Blue Dictionary" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-mbti/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti.svg" width="32" height="32" alt="Frankie MBTI" title="Frankie MBTI" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-cards/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards.svg" width="32" height="32" alt="Frankie Cards" title="Frankie Cards" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-onitama/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama.svg" width="32" height="32" alt="Frankie Onitama" title="Frankie Onitama" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-tarot/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot.svg" width="32" height="32" alt="Frankie Tarot" title="Frankie Tarot" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-owspace-api/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge.svg" width="32" height="32" alt="OWSPACE Archive" title="OWSPACE Archive · API" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-poker/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker.svg" width="32" height="32" alt="Frankie Poker" title="Frankie Poker" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-werewolf/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf.svg" width="32" height="32" alt="Werewolf Local" title="Werewolf Local" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-guitar/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar.svg" width="32" height="32" alt="Frankie Guitar" title="Frankie Guitar" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-generative-art/"><picture data-monochrome="frankie-generative-art"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art-dark.svg"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art.svg" width="32" height="32" alt="Frankie Generative Art Gallery" title="Frankie Generative Art Gallery" /></picture></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-brain/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain.svg" width="32" height="32" alt="Frankie Brain" title="Frankie Brain" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-list/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list.svg" width="32" height="32" alt="Frank’s Life List" title="Frank’s Life List" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-stocks/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks.svg" width="32" height="32" alt="Frankie Stocks" title="Frankie Stocks" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-tarot-api/"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api.svg" width="32" height="32" alt="Frankie Tarot API" title="Frankie Tarot · API" /></a>&nbsp;
  <a href="https://songhaifan.github.io/frankie-goal/"><picture data-monochrome="frankie-goal"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal-dark.svg"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal.svg" width="32" height="32" alt="Frankie Goal" title="Frankie Goal" /></picture></a>
</p>

<p align="center"><sub>Frankie series · Made by <a href="https://github.com/SonghaiFan">Songhai Fan</a></sub></p>

<!-- series-footer:end -->

<p align="right"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/brand/signature-dark.svg"><img src=".github/brand/signature-light.svg" width="90" alt="Frankie"></picture></p>
