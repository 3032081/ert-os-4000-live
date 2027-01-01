from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1]/'index.html').read_text(encoding='utf8')
names = ["function buildAllFormatsPackage","async function exportAllFormatsBundle","async function uploadBundleToGoogleDrive"]
src = '\n'.join(k+html.split(k,1)[1].split('\n}',1)[0]+'\n}' for k in names)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route('**/*', lambda route: route.abort())
    page.evaluate("""async ()=>{
let _packing=false, reads=0, loads=0, found=false;
const GROUND={ready:async()=>{}},PRIV={on:()=>false,cm:m=>m},packEmpty=()=>false,loadSavedSurvey=()=>{loads++;return found},
saveClientMeta=()=>{reads++;throw Error("stop at metadata")};
SOURCE
for(const fn of [exportAllFormatsBundle,uploadBundleToGoogleDrive]){
  found=false; reads=loads=0;
  await fn(0);
  if(reads||loads!==1||_packing)throw Error("stale selection");
  for(const idx of [0,undefined]){
    found=true; reads=loads=0;
    try{await fn(idx)}catch(e){if(e.message!=="stop at metadata")throw e}
    if(reads!==1||loads!==Number(idx===0)||_packing)throw Error("valid selection");
  }
}
}""".replace('SOURCE',src))
    browser.close()
