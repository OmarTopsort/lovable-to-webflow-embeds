# Optional structured customer-story quote — review only

Design reference: Topsort Website Prototype, Lovable project e1059f9a-95dd-4fec-af38-61d8870307bc, latest inspected commit e001cd7d46f7ceabb15c4430e5c4ca982dada59b; `src/components/resources/CustomerStory.css`, `src/components/resources/ResourceArticle.tsx`, `src/pages/JustEatCustomerStory.tsx`; quote styling change c30f1a85604ab90566506d2fd573cfae6452dbbd (Dec 3, 2026). Only the design treatment is reused: 28px/1.4 medium quote, blue first line and left rule, 680px maximum width, 14px attribution with name bold. Do not import the prototype's shortened quote, sample interview, changed CTA, metrics, page copy or other design changes.

## Field mapping

Corporate Webflow Topsort site `64761186cb9c6205851bddcb`. Case Study v2 collection `661463a92507f2e1834aadf5`; collection template page `661463a92507f2e1834aae46` (/casestudy). All three new fields are editable, optional PlainText. No existing item values are populated or migrated.

| CMS field | Slug | CMS field ID | Native text block ID |
|---|---|---|---|
| Quote | quote | 3c2f71f2d7a2ebffa45eeabb57ac7e7b | da904fa9-0647-e275-f4e7-cbf72d543993 |
| Speaker name | speaker-name | 40c19839e931c27dce5eb48fb504cc15 | bdd3bed0-a311-4ea0-d9d2-6d243bc053f6 |
| Speaker title/company | speaker-title-company | 9a7217171752e66635e76e8eed76cdca | a5e4a561-0125-765a-7374-a4d793ccb96f |

Inside existing hidden native metadata block `f7283334-2160-ab58-270a-ace964d4f8c9` (data-cs-native), set each text block's `data-cs-field` attribute to its field slug and bind its text to the matching collection field. Keep the parent hidden; do not paste literal Webflow binding tokens. Existing subtitle, title, industry, thumbnail, metrics and Rich Text Content bindings remain intact.

PART 1 CSS adds the scoped optional quote styles. PART 2 visible markup is unchanged. PART 3 mounts a semantic figure with blockquote and optional figcaption within the existing reading column, after the body and before the existing CTA. The renderer creates no element when Quote is blank or already present in the rich text. Blank attribution lines are not created; the whole figcaption is absent if both are empty. Plain text is assigned using textContent; no HTML interpolation or rewriting of CMS body nodes. Exact normalized word-sequence matching handles punctuation/whitespace variants and consecutive quoted speech separated by attribution; the original rich-text version always wins. Similar but nonidentical text is not automatically rewritten. Short one-to-three-word quotes use exact block/quoted-text matches rather than broad substring matching.

## Preview and release

Use private browser fixtures or Designer preview, not public test CMS entries. Existing CMS stories and 1stDibs content must not be edited. No production publication or merge until explicit approval. Existing quote formatting, article video, CTA, Resources and other pages must remain unchanged. Verify blank fields, each partial attribution, duplicate precedence, and populated quote layout on desktop. Browser fixture: `python topsort-website-embeds/tests/customer-story-quote.test.py` with Playwright and Chromium installed. Test text is synthetic and never enters CMS.
