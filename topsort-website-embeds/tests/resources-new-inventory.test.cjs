// Node 20+: node topsort-website-embeds/tests/resources-new-inventory.test.cjs
// Synthetic test data only. Evaluates the actual production-bound embed module and curator.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const source=fs.readFileSync(path.join(__dirname,'../resources-new.html'),'utf8');
const moduleText=source.match(/<script id="ts-rn-inventory">([\s\S]*?)<\/script>/)[1];
const win={};new Function('window',moduleText)(win);
const api=win.__tsResourceInventory;
const start=source.indexOf('var cms = (function () {');
const end=source.indexOf('  // Keep the static templates',start);
const cms=new Function('window','inventoryAPI',source.slice(start,end)+'\nreturn cms;')(win,api);
const jet="/casestudy/just-eat-takeaway-commerce-ai",heb="/casestudy/heb",held="/casestudy/coles-360-topsort-retail-media";
const record=(href,title,category='Customers',industry='Delivery Apps')=>({href,title,category,industry,tag:category==='Customers'?'Case Study':'Buyer guide'});
const live=[record(jet,"How Just Eat Takeaway.com scaled a live ad business with Commerce AI",'Customers',''),record('https://www.topsort.com'+jet+'/?utm_source=fixture','Duplicate JET','Customers',''),record(heb,"How a Major Supermarket Chain Grew Ad Spend 82.6% While Cutting Cost Per Click by 30%",'Customers','Retailers'),record(held,'Synthetic editorial hold'),{...record('/casestudy/draft-fixture','Synthetic draft'),isDraft:true},{...record('/casestudy/unpublished-fixture','Synthetic unpublished'),lastPublished:null},...Array.from({length:625},(_,i)=>record('/post/fixture-'+i,'Synthetic inventory '+i,'Opinion','')),record('/casestudy/newly-published-fixture','Fresh eligible fixture'),record('https://www.youtube.com/watch?v=one&utm_source=fixture','Video one','Opinion',''),record('https://www.youtube.com/watch?v=two','Video two','Opinion','')];
const snapshot=[record(jet,'Stale JET title','Customers',''),record(held,'Synthetic held snapshot'),record('/casestudy/deleted-fixture','Stale snapshot'),record('/casestudy/draft-fixture','Synthetic draft snapshot'),record('/casestudy/unpublished-fixture','Synthetic unpublished snapshot')];
(async()=>{
 const chunks=[];for(let i=0;i<live.length;i+=100)chunks.push(live.slice(i,i+100));
 const rows=await api.walkFeed({url:'page-1',document:0},{id:'fixture'},d=>({records:chunks[d],next:d+1<chunks.length?'page-'+(d+2):''}),async url=>({url,document:Number(url.split('-')[1])-1}),x=>x);
 assert.equal(rows.length,live.length);assert.equal(chunks.length,7);
 await assert.rejects(api.walkFeed({url:'page-1',document:0},{id:'fixture'},()=>({records:[],next:'page-1'}),async url=>({url,document:0}),x=>x),/Repeated/);
 const merged=api.merge(rows,snapshot,{[jet]:{thumbnail:'https://example.invalid/approved-fixture.webp'}});
 const items=cms.curated(merged).library;
 const j=items.filter(x=>api.key(x.href)===jet);assert.equal(j.length,1);assert.equal(j[0].href,'https://www.topsort.com'+jet);assert.equal(j[0].title,live[0].title);
 assert.equal(api.filterEntries(items,{query:'supermarket chain',type:'Customer story',industry:'Retailers'}).length,1);
 for(const k of [held,'/casestudy/draft-fixture','/casestudy/unpublished-fixture','/casestudy/deleted-fixture'])assert(!merged.some(x=>api.key(x.href)===k));
 assert.equal(api.filterEntries(items,{query:'fresh eligible fixture',type:'Customer story',industry:'Delivery Apps'}).length,1);
 assert.equal(merged.find(x=>api.key(x.href)===jet).thumbnail,'https://example.invalid/approved-fixture.webp');
 assert.equal(items.filter(x=>x.href.includes('youtube.com/watch')).length,2);
 const model=api.controller(items);assert.equal(model.state().entries.length,8);assert(model.state().hasMore);assert.equal(model.grow().entries.length,16);
 assert.equal(model.set({query:'JUST eat takeaway',type:'Customer story',industry:'All'}).total,1);
 assert.equal(model.set({query:'Just Eat Takeaways',type:'Customer story',industry:'All'}).total,1);
 assert.equal(model.set({query:'Just Eat Takeaway',type:'Buyer guide',industry:'All'}).total,0);
 assert.equal(model.set({query:'Synthetic inventory',type:'Buyer guide',industry:'All'}).total,625);assert.equal(model.state().entries.length,8);assert.equal(model.grow().entries.length,16);
 assert.equal(model.reset().entries.length,8);assert.equal(model.state().total,items.length);assert.equal(items.length,630);assert.equal(new Set(items.map(x=>api.key(x.href))).size,items.length);
 console.log('PASS: 7 native pages, 630 eligible records; JET once; ordinary, new, holds, draft, unpublished, dedup, search, combined filters, load more, reset.');
})().catch(error=>{console.error(error);process.exitCode=1;});
