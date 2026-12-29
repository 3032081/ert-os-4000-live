from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    page.evaluate("""()=>{
        openSettings('backup_reset');
        localStorage.ert_probe='ok';
        createDatedBackup(false);
        window.sampleBackup=getDatedBackupsList()[0];
        localStorage.ert_probe='new';
        restoreDatedBackup(0);
    }""")
    assert page.evaluate("localStorage.ert_probe")=='ok'
    assert page.evaluate("""()=>[null,[],{}, {ert_probe:'bad',ert_x:null}].every(kv=>
        !_applyBackupPayload({...sampleBackup,kv}) && localStorage.ert_probe==='ok')""")
    page.evaluate("""()=>{
        localStorage.ert_probe='again';
        restoreBackupFromFile({files:[new File([JSON.stringify(sampleBackup)],'sample.json')]});
    }""")
    page.wait_for_function("localStorage.ert_probe==='ok'")
    for pin in ['', 'wrong', 'customer', 'factory']:
        result=page.evaluate("""async pin=>{
            let removed=false;
            const reset=Function('document','getLockCfg','isFactoryPin','localStorage','location','setStatus','pinTxt','return ('+factoryResetAllData.toString()+')')(
                {getElementById:id=>id==='inpFactoryResetPin'?{value:pin}:null},
                ()=>({users:[{pass:'customer'}]}),async p=>p==='factory',
                {length:1,key:()=> 'ert_probe',removeItem:()=>removed=true},{reload(){}},()=>{},p=>p);
            await reset(); return removed;
        }""",pin)
        assert result==(pin in ['customer','factory'])
    browser.close()
