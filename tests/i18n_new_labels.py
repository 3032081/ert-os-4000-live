"""Offline Chromium audit. Report all localization regressions together."""
import re
from pathlib import Path

from playwright.sync_api import Error, sync_playwright

URL = (Path(__file__).resolve().parents[1] / "index.html").as_uri()
SCREENS = {
    "settings": ("openSettings('keyboard_settings')", {
        "title": "#modalTitle", "buttons": "#modalBody button",
        "labels": "#modalBody label", "options": "#modalBody option"}),
    "opacity": ("S.tomoMode='3d'; openModal('tomo')", {
        "slider": "label:has(#tmAlpha) > span > span:first-child",
        "toggle": "#tmAlphaTog"}),
    "rho": ("openModal('tbl')", {
        "title": "#modalTitle", "columns": "#modalBody th",
        "export": "#modalActionBtn"}),
    "work": ("openModal('workTypes')", {
        "groups": "#modalBody .work-menu h3", "types": "#modalBody [data-work] strong"}),
    "keyboard": ("OSK.open(); document.querySelector('#oskPanel .osk-head button').click()", {
        "tools": "#oskPanel .osk-head button[title]",
        "labels": "#oskPanel .osk-subpanel label",
        "layouts": "#oskCfgMode option", "themes": "#oskCfgTheme option"}),
}
READ = """nodes => nodes.map((el,i) => {
    const option = el.tagName === 'OPTION';
    const copy = el.cloneNode(true);
    copy.querySelectorAll('select').forEach(s => s.remove());
    const text = el.title || copy.textContent;
    const key = el.closest('[data-work]')?.dataset.work || el.id || String(i);
    let clipped = false;
    for(let p=el; p && !option && !el.title; p=p.parentElement){
        const s = getComputedStyle(p);
        if ((['hidden','clip'].includes(s.overflowX) && p.scrollWidth > p.clientWidth+2)
         || (['hidden','clip'].includes(s.overflowY) && p.scrollHeight > p.clientHeight+2)){
            clipped=true; break;
        }
        if (p.matches('button,label,th,#modalTitle')) break;
    }
    return {key,text,clipped,visible:!!(option ? el.parentElement : el).getClientRects().length};
})"""
AR = re.compile(r"[ء-يپچژگکیےٹڈڑھں]")
TECH = {"Pred", "K", "V(mV)", "A-B-M-N", "ρa (Ω·m)", "English", "العربية", "English (EN)", "العربية (AR)"}


def audit(page, lang, baseline, issues):
    page.goto(URL)
    page.evaluate("lang => setLanguage(lang)", lang)
    if page.locator("html").get_attribute("lang") != lang:
        issues.append(f"{lang}: language switch failed")
    for screen, (action, groups) in SCREENS.items():
        try:
            page.evaluate("() => {closeModal(true);" + action + ";}")
            page.wait_for_timeout(350)  # Allow the translation observer and modal transition.
            for group, selector in groups.items():
                prefix = f"{lang}/{screen}/{group}"
                rows = page.locator(selector).evaluate_all(READ)
                if not rows:
                    issues.append(f"{prefix}: no labels")
                if group == "types":
                    expected = page.evaluate("WORK_GROUPS.flatMap(([,keys])=>keys.split(' ')).sort()")
                    if sorted(r["key"] for r in rows) != expected or len(rows) < 22:
                        issues.append(f"{prefix}: incomplete or repeated work IDs")
                if group == "columns" and len(rows) != 13:
                    issues.append(f"{prefix}: expected 13 columns")
                seen = set()
                for row in rows:
                    key = screen, group, row["key"]
                    value = " ".join(row["text"].split())
                    tag = f"{prefix}/{row['key']} {value!r}"
                    if not value or not row["visible"]:
                        issues.append(f"{tag}: empty or hidden")
                    if row["clipped"]:
                        issues.append(f"{tag}: clipped")
                    if value.casefold() in seen:
                        issues.append(f"{tag}: duplicate")
                    seen.add(value.casefold())
                    refs = baseline.setdefault(key, {})
                    refs[lang] = value
                    if value in TECH or not any(c.isalpha() for c in value):
                        continue
                    if lang == "en" and AR.search(value):
                        issues.append(f"{tag}: Arabic in English")
                    elif lang in ("ar", "fa", "ur") and not AR.search(value):
                        issues.append(f"{tag}: missing native script")
                    elif lang in ("fa", "ur") and value == refs.get("ar"):
                        issues.append(f"{tag}: possible Arabic fallback")
        except Error as error:
            issues.append(f"{lang}/{screen}: {error}")


if __name__ == "__main__":
    failures, translations = [], {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for language in ("ar", "en", "fa", "ur"):
            tab = browser.new_page(offline=True, service_workers="block",
                                   viewport={"width": 390, "height": 844})
            try:
                audit(tab, language, translations, failures)
            except Error as exc:
                failures.append(f"{language}: {exc}")
            finally:
                tab.close()
        browser.close()
    for label, versions in translations.items():
        missing = {"ar", "en", "fa", "ur"} - versions.keys()
        if missing:
            failures.append(f"{label}: missing {sorted(missing)}")
    assert not failures, "\n" + "\n".join(failures)
    print(f"Checked {len(translations)} labels in four languages")
