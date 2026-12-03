"""Nonpublic browser fixture test for resources-new.html.

Run from the repo with Python 3, Playwright and Chromium installed:
    python topsort-website-embeds/tests/resources-new-browser.test.py

No network or CMS writes. The test extracts the actual embedded module and curator,
supplies synthetic native Collection List pages, and intercepts destination activation.
"""
from pathlib import Path
from urllib.parse import urlparse, parse_qs, urlencode
from html import escape
import re
import os
from playwright.sync_api import sync_playwright, expect

source = (Path(__file__).resolve().parent.parent / 'resources-new.html').read_text()
polish = re.search(r'<style id="ts-rn-library-polish">([\s\S]*?)</style>', source)[1]
module = re.search(r'<script id="ts-rn-inventory">([\s\S]*?)</script>', source)[1]
start = source.index('var cms = (function () {')
curator = source[start:source.index('  // Keep the static templates', start)]
JET = '/casestudy/just-eat-takeaway-commerce-ai'
JET_TITLE = 'How Just Eat Takeaway.com scaled a live ad business with Commerce AI'
HEB = '/casestudy/heb'
HEB_TITLE = 'How a Major Supermarket Chain Grew Ad Spend 82.6% While Cutting Cost Per Click by 30%'
HELD = '/casestudy/coles-360-topsort-retail-media'
NEW = '/casestudy/newly-published-fixture'
BASE = 'https://www.topsort.com'
FIXTURE = 'http://127.0.0.1:8765'

def row(href, title, industry='', tag='Case Study', **kw):
    return dict(href=href, title=title, industry=industry, tag=tag, **kw)

# JET's published CMS industry and business-type fields are both unset.
customers = [row(HEB, HEB_TITLE)] + [
    row('/casestudy/synthetic-customer-'+str(i), f'Synthetic customer {i}', 'Retailers')
    for i in range(102)
] + [row(JET, JET_TITLE, tag='Launch Story'),
     row(BASE+JET+'/?utm_source=fixture','Duplicate JET fixture'),
     row(HELD,'Synthetic held fixture')]
opinions = [row('/post/synthetic-guide-'+str(i), f'Synthetic guide {i}', tag='Retail Media 101') for i in range(525)]
press = [row('https://www.youtube.com/watch?v=one&utm_source=fixture','Synthetic press one',tag='Press Room',conditional=True),
         row('https://www.youtube.com/watch?v=two','Synthetic press two',tag='Press Room')]
research = [row('https://example.invalid/research-fixture','Synthetic research',tag='Research',text_link=True)]
experts = [row('/insights-by-experts/synthetic-expert','Synthetic expert interview',tag='Expert Insight')]
feeds = dict(customers=customers, opinions=opinions, updates=[], press=press, research=research, experts=experts)
snapshot = [
    dict(href=JET,title='Stale JET snapshot',category='Customers',tag='Launch Story'),
    dict(href=HELD,title='Held snapshot fixture',category='Customers'),
    dict(href='/casestudy/synthetic-draft',title='Synthetic draft fixture',category='Customers'),
    dict(href='/post/synthetic-unpublished',title='Synthetic unpublished fixture',category='Opinion'),
]

def cms_html(r):
    h = escape(r['href'], quote=True)
    link = f'<div class="cms-field-link">{h}</div>' if r.get('text_link') else f'<a class="cms-field-link" href="{h}"></a>'
    if r.get('conditional'):
        link = '<a class="cms-field-link w-condition-invisible" href="/wrong-destination"></a>' + link
    return (f'<div role="listitem" class="w-dyn-item cms-item"><div class="cms-field-title">{escape(r["title"])}</div>'
            f'<div class="cms-field-industry">{escape(r["industry"])}</div>'
            f'<div class="cms-field-card-tag">{escape(r["tag"])}</div>{link}</div>')

def markup(url, missing=False):
    params = parse_qs(urlparse(url).query)
    wrappers = []
    for name, records in feeds.items():
        if missing and name == 'experts':
            continue
        param = name+'_page'
        page = int(params.get(param,['1'])[0])
        start = (page-1)*100
        visible = records[start:start+100]
        content = (f'<div role="list" class="w-dyn-items'+('' if name=='experts' else ' cms-'+name)+'">'+''.join(cms_html(x) for x in visible)+'</div>'
                   if visible else '<div class="w-dyn-empty">No items found.</div>')
        if start+100 < len(records):
            nxt = {k:v[0] for k,v in params.items()}
            nxt[param] = str(page+1)
            content += '<div class="w-pagination-wrapper"><a class="w-pagination-next" href="?'+escape(urlencode(nxt),quote=True)+'">Next</a></div>'
        wrappers.append(f'<div class="w-dyn-list hide" data-rn-feed="{name}">{content}</div>')
    return '''<!doctype html><html><head><style>.hide{display:none}.ts-rh-2g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.ts-rh-2g article{border:1px solid #aaa;padding:12px}.ts-rh-2f{grid-column:span 2}.ts-rh-41{filter:blur(6px)!important}.ts-rh-41.ts-rh-42{filter:none!important}input:focus{outline:2px solid blue!important}[hidden]{display:none!important}</style></head><body>'''+''.join(wrappers)+'''<div id="ts-resources-home"><section id="library"><div id="resource-search"><form data-discovery-search><input aria-label="Search resources" type="search"><select aria-label="Filter by resource type"><option value="All">All resource types</option><option>Customer story</option><option>Buyer guide</option></select><select aria-label="Filter by industry" data-discovery-industry-select><option value="All">All industries</option></select><button type="reset">Reset fixture</button></form></div><div class="ts-rh-2g"><article class="ts-rh-2f"><div class="ts-rh-p"><p class="ts-rh-20 ts-rh-41" style="--rv-delay:220ms">Template</p><h3 class="ts-rh-41" style="--rv-delay:110ms">Static template</h3></div><span><a href="/old-template">Open</a></span></article><article><div class="ts-rh-p"><p class="ts-rh-20 ts-rh-41" style="--rv-delay:220ms">Template</p><h3 class="ts-rh-41" style="--rv-delay:110ms">Static template</h3></div><span><a href="/old-template">Open</a></span></article></div></section></div></body></html>'''

checks = []
def checked(name):
    checks.append(name)
    print('PASS', name, flush=True)

with sync_playwright() as p:
    options = dict(headless=True,args=['--no-sandbox'])
    executable = os.environ.get('CHROMIUM_EXECUTABLE')
    if executable:
        options['executable_path'] = executable
    browser = p.chromium.launch(**options)
    page = browser.new_page(viewport={'width':1280,'height':900})
    page.route('**/*', lambda route: route.abort())
    requested = []
    failure = {'missing':False}

    def initialize(url=FIXTURE+'/resources-new#library'):
        # Entirely in-memory browser pages; fetch is replaced with the fixture response.
        page.set_content(markup(url,failure['missing']))
        page.add_style_tag(content=polish)
        page.add_script_tag(content=module+'\nvar inventoryAPI=window.__tsResourceInventory;\n'+curator)
        urls = {}
        for name, records in feeds.items():
            for n in range(1,max(1,(len(records)+99)//100)+1):
                u = FIXTURE+'/resources-new?'+name+'_page='+str(n)
                urls[u] = markup(u,failure['missing'])
        urls[FIXTURE+'/resources-new'] = markup(FIXTURE+'/resources-new',failure['missing'])
        clean = url.split('#')[0]
        urls[clean] = markup(clean,failure['missing'])
        page.evaluate("""pages=>{window.fixtureRequests=[];window.fetch=async url=>{const key=String(url);fixtureRequests.push(key);if(!(key in pages))throw Error('Unexpected fixture fetch '+key);return {ok:true,status:200,url:key,text:async()=>pages[key]};};}""",urls)
        stats = page.evaluate("""async ([snapshot,url])=>{const live=await inventoryAPI.fetchAll(document,url);const records=inventoryAPI.merge(live,snapshot);const data=cms.curated(records);window.fixtureData=data;const root=document.getElementById('ts-resources-home');const classes={'library-grid':'ts-rh-2g','library-card-wide':'ts-rh-2f','home-kicker':'ts-rh-20','discovery-copy':'ts-rh-p','rv':'ts-rh-41','rv-in':'ts-rh-42'};cms.render(root,name=>classes[name]||name,data);return {raw:live.length,eligible:data.library.length};}""",[snapshot,url])
        requested.extend(page.evaluate('fixtureRequests'))
        return stats

    stats = initialize()
    assert stats == {'raw':635,'eligible':633}, stats
    assert any('customers_page=2' in x for x in requested) and any('opinions_page=6' in x for x in requested)
    checked('Real DOM parser follows independent native pagination through all six feeds')
    cards = page.locator('#library .ts-rh-2g article')
    search = page.get_by_role('searchbox',name='Search resources')
    type_filter = page.get_by_label('Filter by resource type')
    industry = page.get_by_label('Filter by industry')
    more = page.get_by_role('button',name='Load more resources')
    expect(cards).to_have_count(8)
    search.click()
    assert search.evaluate("(el)=>getComputedStyle(el).outlineStyle") == "none"
    assert search.evaluate("(el)=>getComputedStyle(el).boxShadow") == "none"
    assert search.evaluate("(el)=>getComputedStyle(el.closest('form')).boxShadow") == "none"
    assert cards.evaluate_all("(els)=>els.every(el=>!el.classList.contains('ts-rh-2f')&&[el,...el.querySelectorAll('p,h3')].every(n=>!n.classList.contains('ts-rh-41')&&getComputedStyle(n).filter==='none'))")
    assert len(set(cards.evaluate_all("(els)=>els.map(el=>Math.round(el.getBoundingClientRect().top))"))) == 2
    checked('Search has no blue focus ring; eight sharp cards fill exactly two four-column desktop rows')
    more.click(); expect(cards).to_have_count(16)
    assert len(set(cards.evaluate_all("(els)=>els.map(el=>Math.round(el.getBoundingClientRect().top))"))) == 4
    assert cards.evaluate_all("(els)=>els.every(el=>[el,...el.querySelectorAll('p,h3')].every(n=>getComputedStyle(n).filter==='none'))")
    checked('Browse and Load more append eight cards, not the entire inventory')
    search.fill('Just Eat Takeaways'); expect(cards).to_have_count(1); expect(cards.locator('h3')).to_have_text(JET_TITLE)
    search.fill('Just Eat Takeaway'); expect(cards).to_have_count(1); expect(cards.locator('h3')).to_have_text(JET_TITLE)
    expect(cards.locator('a')).to_have_attribute('href',BASE+JET)
    assert page.evaluate('path=>fixtureData.library.filter(r=>inventoryAPI.key(r.href)===path).length',JET)==1
    checked('JET is unique, uses published title and exact case-study destination')
    type_filter.select_option('Customer story'); expect(cards).to_have_count(1)
    industry.select_option('Retailers'); expect(cards).to_have_count(0)
    expect(page.locator('[data-discovery-empty]')).to_be_visible()
    checked('JET is searchable as a customer story; missing CMS industry is not fabricated')
    search.fill('Supermarket Chain'); expect(cards).to_have_count(1); expect(cards.locator('h3')).to_have_text(HEB_TITLE)
    checked('Existing HEB story passes combined text, resource type and industry filters')
    page.get_by_role('button',name='Reset fixture').click(); expect(cards).to_have_count(8)
    expect(search).to_have_value(''); expect(type_filter).to_have_value('All'); expect(industry).to_have_value('All')
    checked('Form reset restores unfiltered first page')
    for q in ['Synthetic held fixture','Synthetic draft fixture','Synthetic unpublished fixture','Fresh eligible fixture']:
        search.fill(q); expect(cards).to_have_count(0)
    checked('Held live fixture and snapshot-only draft/unpublished items never render')
    search.fill('Synthetic guide'); type_filter.select_option('Buyer guide'); expect(cards).to_have_count(8); more.click(); expect(cards).to_have_count(16)
    checked('Search results paginate even when many hundreds match')
    search.fill('Synthetic press'); type_filter.select_option('All'); expect(cards).to_have_count(2)
    assert set(cards.locator('a').evaluate_all('(els)=>els.map(a=>a.getAttribute("href"))'))=={'https://www.youtube.com/watch?v=one&utm_source=fixture','https://www.youtube.com/watch?v=two'}
    checked('Conditional hidden link excluded and distinct external query IDs retained')
    search.fill('Synthetic research'); expect(cards).to_have_count(1); expect(cards.locator('a')).to_have_attribute('href','https://example.invalid/research-fixture')
    search.fill('Synthetic expert'); expect(cards).to_have_count(1)
    checked('Research text-link and expert collection inputs are read correctly')
    customers.append(row(NEW,'Fresh eligible fixture','Delivery Apps'))
    initialize(FIXTURE+'/resources-new?opinions_page=4#library')
    search.fill('Fresh eligible fixture'); type_filter.select_option('Customer story'); industry.select_option('Delivery Apps')
    expect(cards).to_have_count(1); expect(cards.locator('a')).to_have_attribute('href',BASE+NEW)
    checked('Newly eligible last-page story appears without code change; deep-link pagination resets to first page')
    page.get_by_role('button',name='Reset fixture').click(); expect(cards).to_have_count(8); expect(search).to_have_value('')
    search.fill('Just Eat Takeaway'); expect(cards).to_have_count(1)
    expect(cards.locator('a')).to_have_attribute('href',BASE+JET)
    page.evaluate("""()=>{window.clickedFixtureDestination=null;document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(a){e.preventDefault();window.clickedFixtureDestination=a.href;}},true);}""")
    cards.locator('a').dispatch_event('click')
    assert page.evaluate('window.clickedFixtureDestination')==BASE+JET
    checked('Browser click event targets exact approved JET URL; no live navigation')
    failure['missing'] = True
    try:
        initialize()
        raise AssertionError('Missing feed was accepted')
    except Exception as exc:
        assert 'Missing resource collection: experts' in str(exc),str(exc)
    checked('Missing feed rejects instead of silently admitting stale snapshots')
    browser.close()
print(f'PASS {len(checks)} browser fixture checks; no network or CMS test records.')
