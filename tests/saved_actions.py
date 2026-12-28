from pathlib import Path
from playwright.sync_api import sync_playwright
html = (Path(__file__).resolve().parents[1]/'index.html').read_text(encoding='utf8')
names = ['exportSavedCsv','exportSavedKml','openSavedAiReport','printSavedSurvey']
src = '\n'.join('function '+name+'(idx){'+html.split('function '+name+'(idx){',1)[1].split('}',1)[0]+'}' for name in names)
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.add_script_tag(content=src)
    page.evaluate("""names=>{
      let loaded=false, calls=0;
      window.loadSavedSurvey=()=>loaded;
      window.exportCsv=window.exportKml=window.openModal=window.exportAiPdfReport=()=>calls++;
      for(const name of names){
        loaded=false; calls=0; window[name](0);
        if(calls!==0) throw Error(name);
        loaded=true; window[name](0);
        if(calls!==1) throw Error(name);
      }
    }""",names)
    browser.close()
