# Customer story rich-text video — unpublished review

Design reference: Topsort Website Prototype, Denis's Dec 3 2026 Lovable change aeea6209dbc87b0c99729fda103a82b701cd29fc (latest inspected e001cd7d46f7ceabb15c4430e5c4ca982dada59b), src/components/resources/CustomerStory.css and src/pages/JustEatCustomerStory.tsx. Apply only the video treatment: 16:9 frame, 16px corner radius, blue 68px play button, overlay, and 40px/48px article margins. Do not reuse the sample recap video or its caption, change the CTA, quote wording, metrics or other sections.

## Existing CMS binding

Case Study v2 collection 661463a92507f2e1834aadf5; template 661463a92507f2e1834aae46. Use existing Rich Text Content (slug rich-text-content, field ID 37d697188485463554a3d9cc39bf6900). In Webflow's rich-text editor, insert a native Video at a section boundary and paste the approved YouTube URL. No new CMS field, hardcoded customer URL mapping in the renderer, or test entry. Existing HTML is preserved; only the native video figure is inserted at the chosen position.

The shared PART 3 renderer processes the native video figure in the moved body, preserving any existing caption. YouTube previews use the video's own thumbnail and Denis's blue play button; the privacy-enhanced YouTube iframe is created on a click, with normal controls and audio, not autoplay on page load. Non-YouTube media retain their existing player. Ordinary body links are not transformed. No placeholder caption is introduced.

## Approved video mapping (KK, Dec 3 2026, group DM)
| Story | Video URL | Placement for review | Slack source |
|---|---|---|---|
| /casestudy/despegar | https://youtu.be/RjAMyMXAfXg | After the existing approach section, before Topsort’s Decision Engine: High-Level Overview | https://topsort.slack.com/archives/C0CLQLXMHQU/p1796330835535439 |
| /casestudy/magalu | https://youtu.be/joSN6DH5sC4 | After The Solution, before the Furniture Brand During Black Friday 2024 section | https://topsort.slack.com/archives/C0CLQLXMHQU/p1796330849289149 |
| /casestudy/cencosud | https://youtu.be/mGD3u9JVpGg | After Solution / Key Features Implemented, before Impact | https://topsort.slack.com/archives/C0CLQLXMHQU/p1796330862499079 |

These placements adapt Denis's in-article example to the actual headings, rather than copying JET's text or inventing new headings. KK confirmed 1stDibs has not yet been uploaded to YouTube; JET has no approved video link. Both remain untouched. Only stage edits to English story bodies and template; preserve original publication statuses, don't publish individual CMS items, don't publish any domain, and don't merge this review branch until approval.

Verification: run the private desktop test `python topsort-website-embeds/tests/customer-story-videos.test.py` with Playwright/Chromium installed. This intercepts the external player network call; actual YouTube playability and audio in Designer/staging are separate manual checks.
