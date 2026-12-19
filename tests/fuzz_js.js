const {JSDOM}=require('jsdom');const fs=require('fs');
const w=new JSDOM(fs.readFileSync('_build/page.html','utf8'),{runScripts:'dangerously'}).window;
const pairs=JSON.parse(fs.readFileSync('_build/pairs.json'));
fs.writeFileSync('_build/out_js.json',JSON.stringify(pairs.map(([a,b])=>w.ATL._t.fusion(a,b))));
