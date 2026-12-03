"""Private desktop tests; no CMS writes or production copy."""
from pathlib import Path
import os
import re
from html import escape
from playwright.sync_api import sync_playwright

source = (Path(__file__).resolve().parent.parent / "customer-story.html").read_text()
css = re.search(r'<style id="ts-cs-optional-quote-style">([\s\S]*?)</style>', source)[1]
js = source.split("// BEGIN OPTIONAL CASE STUDY QUOTE", 1)[1].split("// END OPTIONAL CASE STUDY QUOTE", 1)[0]
quote = 'A synthetic quote used only in a private browser test. A second sentence remains unchanged.'
def check(page, value, name, role, body, expected):
    fields = "".join('<div data-cs-field="'+k+'">'+escape(v)+'</div>' for k,v in [
      ('quote',value),('speaker-name',name),('speaker-title-company',role)])
    page.set_content('<html lang="en"><style>:root{--background:0 0% 100%;--foreground:222 23% 13%;--muted-foreground:215 14% 42%;--home-blue:214 96% 65%}#ts-customer-story,#ts-customer-story *,#ts-customer-story *::before,#ts-customer-story *::after{box-sizing:border-box!important}body{font:16px/1.8 Arial,sans-serif}article{max-width:800px;margin:40px auto}figure{margin:0}'+css+'</style><body><div id="ts-customer-story"><article class="ts-cs-prose"><div data-cs-body>'+body+'</div><div id="after">Existing following content</div></article></div><div data-cs-native hidden>'+fields+'</div></body></html>')
    page.add_script_tag(content=js+'\nmountOptionalCaseStudyQuote(document,document.querySelector("[data-cs-body]"));')
    fig=page.locator("[data-cs-optional-quote]")
    assert fig.count()==expected, (value,body,fig.count())
    assert page.locator("[data-cs-body]").evaluate("(el)=>Array.from(el.childNodes).filter(n=>!(n.nodeType===1&&n.hasAttribute('data-cs-optional-quote'))).map(n=>n.nodeType===1?n.outerHTML:n.textContent).join('')")==body
    if expected:
        assert fig.locator("blockquote p").inner_text()==value
        assert fig.locator("figcaption").count()==int(bool(name.strip() or role.strip()))
        assert fig.locator(".ts-cs-structured-quote-name").count()==int(bool(name.strip()))
        assert fig.locator(".ts-cs-structured-quote-role").count()==int(bool(role.strip()))
        assert fig.locator("blockquote p").evaluate("(e)=>getComputedStyle(e).fontWeight")=="500"
        assert fig.locator("blockquote p").evaluate("(e)=>getComputedStyle(e).fontSize")=="28px"
        assert fig.bounding_box()["width"]<=680
        assert fig.evaluate("(e)=>e.scrollWidth<=e.clientWidth")
    return page.locator("#after").bounding_box()["y"]

with sync_playwright() as p:
    opts={"headless":True,"args":["--no-sandbox"]}
    if os.environ.get("CHROMIUM_EXECUTABLE"): opts["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=p.chromium.launch(**opts)
    page=browser.new_page(viewport={"width":1363,"height":900})
    body="<p>Existing body markup.</p>"
    attributed=check(page,quote,"Synthetic speaker","Synthetic role",body,1)
    unattributed=check(page,quote,"","",body,1)
    assert attributed>unattributed
    name_only=check(page,quote,"Synthetic speaker","",body,1)
    role_only=check(page,quote,"","Synthetic role",body,1)
    assert name_only==role_only and unattributed<name_only<attributed
    baseline=check(page,"","","",body,0)
    assert check(page,"   ","Synthetic speaker","Synthetic role",body,0)==baseline
    assert check(page,"{{unresolved}}","","",body,0)==baseline
    check(page,quote,"","",'<blockquote><p>'+quote+'</p><p>Existing credit</p></blockquote>',0)
    check(page,quote,"","",'<p>“A synthetic quote used only in a <strong>private browser test.</strong>” said an example speaker. “A second sentence remains unchanged.”</p>',0)
    check(page,quote,"","",'<blockquote><p>A synthetic quote used only in a private browser test.</p><p>A second sentence remains unchanged.</p></blockquote>',0)
    check(page,quote,"","",'<p>A different quote used only in a private browser test. A second sentence remains unchanged.</p>',1)
    check(page,"<script>alert(1)</script>","","",body,1)
    browser.close()
print("PASS: attributed, blank, partial attribution, no gap, unresolved field, duplicate, distinct quote, and plain-text safety.")
