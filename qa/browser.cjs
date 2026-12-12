const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
(async()=>{
 const browser=await chromium.launch({headless:true});
 try {
 for(const layout of ['xbox','arcade']){
 const page=await browser.newPage({viewport:{width:640,height:216}});
 const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.addInitScript(()=>{
 window.testPad={id:'Synthetic QA',index:0,connected:true,mapping:'standard',timestamp:0,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false,touched:false,value:0}))};
 Object.defineProperty(navigator,'getGamepads',{value:()=>[window.testPad]});
 });
 await page.goto(pathToFileURL(require('node:path').resolve('index.html')).href+'?controller='+layout);
 await page.waitForTimeout(500);
 assert.equal(await page.locator('svg[viewBox="0 0 640 216"]:visible').count(),1);
 const before=await page.screenshot({omitBackground:true});
 await page.evaluate(()=>{testPad.buttons[0]={pressed:true,touched:true,value:1};testPad.axes[0]=0.8;testPad.buttons[6]={pressed:true,touched:true,value:0.7};});
 await page.waitForTimeout(500);
 const after=await page.screenshot({omitBackground:true,path:'qa-'+layout+'.png'});
 assert.notDeepEqual(before,after,'synthetic input must change rendering');
 assert.deepEqual(errors,[]);
 await page.close();
 }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
