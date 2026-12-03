# 电子版单向历: culture, medium, implementation

Research date: 2026-12-02. Primary-source research before composition. This dedicated app agent acts as the fresh-context background researcher requested by the research skill. No secrets, accounts, paid API calls or archive downloads were used.

## Editorial thesis and recommendation

**Interpretation:** a calendar date is both an address in software and a small occasion for reading. The introduction should connect the calendar's bookshop and editorial origins to the engineering of an addressable image. It should not reproduce the app's self-explanatory controls.

**Pages recommendation: keep, with a distinct role.** A short cultural and technical essay adds context absent from the viewer and gives developers the important distinction between an image-link API and a local archive. Put one genuine application visual first, then let typography and whitespace carry the story. Link directly to viewer and docs.

## Claim ledger

| Status | Claim / boundary | Owning evidence |
| --- | --- | --- |
| Confirmed, historical self-description | OWSPACE's official introduction dates 单向街图书馆 to late 2005, names Benjamin's One-Way Street as the name's origin, and describes a later move toward books, salons and design under 单向空间. This is the brand's own history, not independent reporting. | https://www.owspace.com/mindex.html |
| Confirmed, publisher description | The developer-authored App Store description explicitly connects daily 宜忌 with old-almanac ritual and selected literary quotations. It describes an AR companion for the 2018–2019 desk calendars. This is historical product context, not a claim that AR currently works. | https://apps.apple.com/cn/app/%E5%8D%95%E5%90%91%E5%8E%86/id1140390095 |
| Confirmed, edition-specific | A publisher article dated 2022-10-27 describes collecting reader questions and selecting more than 50 for the 2023 black-and-gold calendar. It also describes monthly invitations to shared everyday activities. Do not generalize those features to every edition. | https://static.owspace.com/wap/298667.html |
| Confirmed, limited | Official calendar page exists but extracted content is images only. It does not support claims about present stock, current editions, distribution permission or a complete digital archive. | https://www.owspace.com/calendar.html |
| Confirmed, code | calendar() validates real Gregorian YYYY-MM-DD dates, then constructs original image and wsrv.nl WebP URLs. It includes attribution and availability: unverified. It never fetches images. | src/calendar.js:1–24; https://github.com/SonghaiFan/frankie-owspace-api/blob/main/src/calendar.js |
| Confirmed, code | today() uses Intl.DateTimeFormat with IANA timezone, default Asia/Shanghai. Server image routes issue 302 redirects; metadata and image availability are separate. JSON reads allow CORS. | src/calendar.js:26–34; src/server.js:10–54; https://github.com/SonghaiFan/frankie-owspace-api/blob/main/src/server.js |
| Confirmed, code | Preview's initial date is browser-local today, unlike API default today; navigation uses UTC noon for calendar arithmetic. Ink mode removes visual effects and supports slow-update screens. No claim of hardware testing. | index.html:85–90, 101–109, 148–150, 183–196 |
| Confirmed, code | Separate Python archive script requests HTTPS originals, reuses JPEG-signature-valid local files, writes year manifests with statuses, byte sizes and SHA-256. It records unavailable responses. API does not serve those files. JPEG signature checking is not full image integrity validation. | scripts/fetch-calendar.py; src/server.js; README.md#archive-multiple-years |
| Confirmed, project assertion | Project labels itself non-profit, unofficial, community maintained and credits calendar content/images to OWSPACE. These assertions do not establish permission from rights holders. | README.md introduction and Credits; src/server.js:28–31 |
| Interpretation | Moving from physical tear-off pages to date-addressed images changes how a reader can revisit a day. This is this introduction's framing, not a quotation or philosophy attributed to the publisher. | Inference from publisher description and source code above. |
| Unknown / do not claim | Complete date coverage; current upstream availability; an endorsement or license grant; accuracy of quotations; current paper-calendar publication plans; hosting reliability; e-ink hardware compatibility. | Not established by consulted evidence. |

## Research limits

Search results contained secondary accounts about paper publication ending, but no matching first-party announcement was verified, so it is omitted. No complete archive scan or live image availability survey was performed. The App Store copy refers to old editions. Cultural descriptions are attributed, edition-specific, and paraphrased. The 2023 case is a concrete editorial example, not the project's own practice. Calendar artwork and quotations are not transcribed into a new content database.

## 最新语言决定

用户明确要求「单向历中文就好」。介绍页现仅维护中文：根路由与原 `/zh/` 均呈现同一中文内容，canonical 统一指向根路由，移除语言切换及英文营销文案。对外品牌为「电子版单向历」（2026-12-03 由 OWSPACE Archive 更名）；保留技术标识、原始出处及归属信息。首屏打开日历／接入文档链接点击区域不低于 44px。
