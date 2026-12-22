const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
for(const f of process.argv.slice(2)){await p.goto('file://'+process.cwd()+'/'+f+'.html');await p.waitForTimeout(400);
await p.pdf({path:f+'.pdf',format:'A4',printBackground:true});
await p.setViewportSize({width:794,height:1123});await p.screenshot({path:f+'.png',fullPage:true});}
await b.close();})();
