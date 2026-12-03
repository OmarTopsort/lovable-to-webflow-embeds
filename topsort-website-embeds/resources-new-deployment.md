# Resources-new inventory refactor — deployment checklist

Scope: `/resources-new` only, not the canonical /resources, redirects, shared code, navbar, homepage or standalone sites.

## Findings
- The former renderer unconditionally rejected four held case-study paths, including the approved and now published Just Eat Takeaway story.
- The old merge admitted all 394 historical snapshot entries independently of CMS publication, including stale or missing records. Five current Collection Lists are unfiltered dynamic lists with a 100-item limit and no native pagination; Blog Posts (170 records) and Newsroom (207 records) exceed it.
- Four published expert interviews are present in the historical snapshot but the page has no corresponding live feed. A fifth expert record is a draft. A separate native Collection List for the existing Insights By Experts collection is necessary to preserve published interviews and exclude drafts without a static allowlist. This changes page bindings, not CMS schema or editorial policy.

## Required Webflow page configuration before syncing
On Resources New (page 6b06d72f958eb5af80cf82d5), preserve existing fields, conditional link bindings and styles. Configure each existing wrapper with dynamic mode, no filters, offset 0, no total limit, and native pagination (100 per page); retain the generated next links. Mark wrapper with `data-rn-feed` values:
- customers: 977d802c-bc2f-a68b-cf20-b0d98aa157ca
- opinions: 977d802c-bc2f-a68b-cf20-b0d98aa157d0
- updates: 977d802c-bc2f-a68b-cf20-b0d98aa157d6
- press: 977d802c-bc2f-a68b-cf20-b0d98aa157dc
- research: 977d802c-bc2f-a68b-cf20-b0d98aa157e2

Add a hidden, page-local sixth dynamic list bound to the existing Insights By Experts collection (6797c1dddbab87cf9cd7b21f), wrapper marker `data-rn-feed="experts"`, list class `cms-experts`. Bind title to `title`, thumbnail to `thumbnail-image-2`, date to `publish-time`, and link to current collection page. Use the existing `cms-field-title`, `cms-field-thumbnail`, `cms-field-date`, `cms-field-link` field classes. Native pagination as above. No CMS records, fields or publication states need modification.

Sync only PART 2, PART 4 and PART 10 of resources-new.html after verifying all six feeds and raw published markup. Native next anchors must appear within each respective Webflow wrapper with class `w-pagination-next`; no pagination key is guessed. Hidden lists are fetched until each has no next link. Any missing feed, cycle or network error fails closed; static templates remain hidden.

## Verification
Run the fixture test with Node: `node topsort-website-embeds/tests/resources-new-inventory.test.cjs`. It exercises the actual embedded module and curator against seven synthetic pages. No test records are created in CMS. It is not a substitute for actual Webflow browser integration testing. Before a corporate production release, inspect raw HTML and real browser output: confirm JET and an ordinary story each searchable, click JET and validate its actual case-study destination, check held records absent, all six feed pagination chains complete, combined filters and clearing/resetting controls, load-more and duplicate handling. Verify unrelated pending changes are not published; if single-page publishing is unavailable, ask approval before a site-wide release.
