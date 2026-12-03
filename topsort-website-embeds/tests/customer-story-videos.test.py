"""Private desktop fixture for the actual embedded video module; no CMS writes."""
from pathlib import Path
import re, os
from playwright.sync_api import sync_playwright

source=(Path(__file__).resolve().parent.parent/"customer-story.html").read_text()
css=re.search(r'<style id="ts-cs-richtext-video-style">([\s\S]*?)</style>',source)[1]
js=source.split("// BEGIN CUSTOMER STORY RICH TEXT VIDEO",1)[1].split("// END CUSTOMER STORY RICH TEXT VIDEO",1)[0]
urls=["RjAMyMXAfXg","joSN6DH5sC4","mGD3u9JVpGg"]
with sync_playwright() as p:
    options={"headless":True,"args":["--no-sandbox"]}
    if os.environ.get("CHROMIUM_EXECUTABLE"): options["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=p.chromium.launch(**options)
    page=browser.new_page(viewport={"width":1363,"height":1000})
    page.route("**/*",lambda route: route.abort())
    for ident in urls:
        page.set_content('<html><style>:root{--foreground:222 23% 13%;--border:214 22% 88%;--home-blue:214 96% 65%;--primary-foreground:0 0% 100%;--muted-foreground:215 14% 42%}*{box-sizing:border-box}article{max-width:800px;margin:40px auto}'+css+'</style><body><div id="ts-customer-story"><article class="ts-cs-prose"><div data-cs-body><p id="before">Before</p><figure data-rt-type="video" class="w-richtext-figure-type-video"><div><iframe title="Interview" src="https://www.youtube.com/embed/'+ident+'"></iframe></div><figcaption>Existing caption</figcaption></figure><p id="after">After</p><a href="https://youtu.be/'+ident+'">Ordinary link</a></div></article></div></body></html>')
        page.add_script_tag(content=js+'\nmountCustomerStoryVideos(document,document.querySelector("[data-cs-body]"));')
        frame=page.locator(".ts-cs-story-video-frame")
        assert frame.count()==1
        assert frame.locator("iframe").count()==0
        assert page.locator("figcaption").inner_text()=="Existing caption"
        box=frame.bounding_box(); assert abs(box["width"]/box["height"]-16/9)<.02
        assert frame.locator("button").count()==1
        assert page.locator("#before").inner_text()=="Before" and page.locator("#after").inner_text()=="After"
        assert page.locator("a").count()==1
        page.evaluate('mountCustomerStoryVideos(document,document.querySelector("[data-cs-body]"))')
        assert frame.count()==1
        frame.locator("button").click()
        assert frame.locator("iframe").get_attribute("src")=="https://www.youtube-nocookie.com/embed/"+ident+"?autoplay=1&playsinline=1&rel=0"
        assert frame.locator("button").count()==0
        assert frame.locator("iframe").get_attribute("allowfullscreen") is not None
    browser.close()
print("PASS: three approved IDs, 16:9 frame, no autoplay before click, exact click destination, caption and body preservation, idempotent rendering.")
