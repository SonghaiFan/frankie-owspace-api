# Landing asset inventory

Collected and inspected before redesign, 2026-12-02.

## Design read

Editorial monochrome calendar; the printed date leaf is the visual hammer. One primary action, large authentic UI, three image-supported value chapters. Preserve established public brand and EN/Chinese support.

## Evidence

| Source | Dimensions | Provenance |
| --- | --- | --- |
| `site/assets/preview.png` | pixelWidth: 1200, pixelHeight: 1000 | Existing actual-app capture; see GUIDE.md. |

Hero source: `site/assets/preview.png`. Existing stills retain original capture provenance; this inventory does not imply a fresh capture. Approved app icon/lockup comes from public branding (client/public for Werewolf); the handwritten Frankie signature is reused unchanged. OWSPACE retains its own identity and content attribution.

## Motion

No existing genuine GIF found during collection. A safe actual-app interaction will be recorded if runtime is available; still images will not be passed off as a recording.

No secrets, private account data or paid API calls are used.

Fresh motion: `site/assets/demo-recorded.gif`, captured from actual browser interactions on 2026-12-02. Frames sampled at 1 fps and compressed to 900 px; timing is retimed for explanation, not a performance measurement. Calendar viewer ink mode switching; no archive data modified.

## Editorial revision, 2026-12-02

The later story brief supersedes the initial three-image-chapter plan above. The public introduction now uses `preview.png` exactly once as its opening application visual. `demo-recorded.gif` remains preserved and inventoried, but is not rendered. Subsequent chapters explain culture and implementation through source-backed text. See RESEARCH.md and DESIGN.md.

## Print-table hero, 2026-12-03

No raster assets added to the repository. The hero shows 34 real daily calendar images (fixed 2025 dates), hotlinked through the same wsrv.nl proxy the API returns as `imageUrl`, at 420px WebP. Calendar content and images belong to OWSPACE; the page's attribution line covers them. The user's reference photo guided composition only and is not committed, copied or traced. `preview.png` remains the only local image in the body.

## Special-day leaves, 2026-12-03

Supersedes the hotlinked hero above. Twelve thumbnails `site/assets/leaf-YYYY-MM-DD.webp` (440 px wide, grayscale WebP q70, 181 KB in total), made by `python3 site/landing.py --leaves data/images` from the local archive originals. The archive itself (`data/images`, gitignored, 4,021 JPEGs 2001–2026) is not copied or modified. Each page's header was read to confirm date and occasion. Calendar content and images belong to OWSPACE; the page's attribution line covers them. A 2021 page that is a car advertisement was deliberately excluded.

| Date | Occasion | Page style |
| --- | --- | --- |
| 2016-02-14 | 情人节 · 宜绝配 | 2015–2018 vertical sidebar |
| 2019-10-01 | 国庆节 · 宜面基 | 2019 OCTOBER header |
| 2020-02-29 | 闰日 · 宜琴瑟和鸣 | 2020 framed |
| 2021-02-12 | 春节 · 宜促膝长谈 | 2021 two-panel desk calendar |
| 2022-02-01 | 春节 · 宜虎虎生威 | 2022 oversized date |
| 2022-05-13 | 王小波 70 周年诞辰 · 宜叛逆 | 2022 portrait (centre leaf) |
| 2022-05-24 | 鲍勃·迪伦生日 · 忌不告而别 | 2022 portrait |
| 2023-09-29 | 中秋节 · 宜望月随想 | 2023 September numerals |
| 2023-12-22 | 冬至 · Q&A | 2023 grey question page |
| 2024-12-25 | 圣诞节 · 宜接受乌有 | 2024 dark frame |
| 2025-12-31 | 年末 · 宜再见明天 | 2025 |
| 2026-01-01 | 元旦 · 宜大步行走 | 2026 |
