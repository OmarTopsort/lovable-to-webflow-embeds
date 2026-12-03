# Resources-new inventory refactor — deployment checklist

Scope: `/resources-new` only, not the canonical /resources, redirects, shared code, navbar, homepage or standalone sites.

## Findings
- The former renderer unconditionally rejected four held case-study paths, including the approved and now published Just Eat Takeaway story.
- The old merge admitted all 394 historical snapshot entries independently of CMS publication, including stale or missing records. Five current Collection Lists are unfiltered dynamic lists with a 100-item limit and no native pagination; Blog Posts (170 records) and Newsroom (207 records) exceed it.
- Four published expert interviews are present in the historical snapshot but the page has no corresponding live feed. A fifth expert record is a draft. A separate native Collection List for the existing Insights By Experts collection is necessary to preserve published interviews and exclude drafts without a static allowlist. This changes page bindings, not CMS schema or editorial policy.

## Webflow page configuration
On Resources New (page 6b06d72f958eb5af80cf82d5), preserve existing fields, conditional link bindings and styles. Configure each existing wrapper with dynamic mode, no filters, offset 0, and native pagination (100 per page); clear the explicit limit (the API reports its default as 100); retain the generated next links. Mark wrapper with `data-rn-feed` values:
- customers: 977d802c-bc2f-a68b-cf20-b0d98aa157ca
- opinions: 977d802c-bc2f-a68b-cf20-b0d98aa157d0
- updates: 977d802c-bc2f-a68b-cf20-b0d98aa157d6
- press: 977d802c-bc2f-a68b-cf20-b0d98aa157dc
- research: 977d802c-bc2f-a68b-cf20-b0d98aa157e2

Add a hidden, page-local sixth dynamic list bound to the existing Insights By Experts collection (6797c1dddbab87cf9cd7b21f), wrapper marker `data-rn-feed="experts"`, native `.w-dyn-items` under its marked wrapper (no new global style required). Bind title to `title`, thumbnail to `thumbnail-image-2`, date to `publish-time`, and link to current collection page. Use the existing `cms-field-title`, `cms-field-thumbnail`, `cms-field-date`, `cms-field-link` field classes. Native pagination as above. No CMS records, fields or publication states need modification.

Sync only PART 2, PART 4 and PART 10 of resources-new.html after verifying all six feeds and raw published markup. Native next anchors must appear within each respective Webflow wrapper with class `w-pagination-next`; no pagination key is guessed. Hidden lists are fetched until each has no next link. Any missing feed, cycle or network error fails closed; static templates remain hidden.

## Verification
Run the fixture test with Node: `node topsort-website-embeds/tests/resources-new-inventory.test.cjs`. It exercises the actual embedded module and curator against seven synthetic pages. No test records are created in CMS. It is not a substitute for actual Webflow browser integration testing. Before a corporate production release, inspect raw HTML and real browser output: confirm JET and an ordinary story each searchable, click JET and validate its actual case-study destination, check held records absent, all six feed pagination chains complete, combined filters and clearing/resetting controls, load-more and duplicate handling. Verify unrelated pending changes are not published; if single-page publishing is unavailable, ask approval before a site-wide release.

## Verification record — December 3, 2026

- 15 model/curator assertions passed on seven synthetic native pages with 630 eligible records.
- 13 Chromium DOM fixture checks passed on 635 raw rows (633 eligible after duplicate and hold removal). The fixture used the actual module and curator from commit `0017f9513f11fc7c074e3b89f427ee1c2b546e9b` (normalized source fingerprints 39cc8429 and 8c315d95). It exercised independent pagination, empty lists, native field shapes, conditional links, search, combined filters, clearing/reset, load more, new eligibility on a later page, duplicate handling and the click event's exact JET URL. Live navigation was prevented in the fixture. The committed browser test extracts the module/curator directly from the embed.
- JET's CMS record is published, but both Industry and Business Type are unset. Its title/search and Customer story filter work without an invented classification; an industry-specific filter will only include it if valid metadata is supplied. The H-E-B fixture exercises the existing approved Retailers classification.
- Actual public HTML and live case-study navigation could not be independently fetched in this session. The workspace's page-branch API returned `not_enterprise_plan_site`; single-page publish is an Enterprise capability and the earlier attempt was rejected. A site-wide publish may include unrelated pending changes. Do not sync a partially configured page to main or publish until the six live feeds and article destination are verified and any broader release is explicitly approved.

Browser fixture: `CHROMIUM_EXECUTABLE=/usr/bin/chromium python topsort-website-embeds/tests/resources-new-browser.test.py` (or omit the environment variable for Playwright-managed Chromium).

## Integration follow-up

- Existing five wrappers plus the new page-local expert wrapper `91dc9e2b-41c6-f4b6-c0d6-62cd79e9fcb9` now have unique `data-rn-feed` markers, native pagination settings of 100 items per page, and native Previous/Next elements. The API reports its default limit as 100 even after clearing it; public pagination output remains a release check. The new expert fields use existing class names and CMS bindings; no CMS records or schemas were changed.
- The parser selects the native list within the marked wrapper, so the expert feed needs no new site-wide CSS class.
- Search accepts a simple plural suffix where the corresponding exact singular word exists, including both Just Eat Takeaway and Just Eat Takeaways, without adding a per-record alias.
- No public browser verification or broader corporate release is claimed.
