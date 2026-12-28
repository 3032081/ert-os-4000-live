from pathlib import Path
from playwright.sync_api import sync_playwright

ASK = {
  "ar": [
    [
      "اشرح مصفوفة Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "اشرح مصفوفة Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "اشرح مصفوفة Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "اشرح مصفوفة Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "اشرح مصفوفة Full‐Matrix?",
      "Full-Matrix"
    ]
  ],
  "en": [
    [
      "Explain the array Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "Explain the array Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "Explain the array Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "Explain the array Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "Explain the array Full‐Matrix?",
      "Full-Matrix"
    ]
  ],
  "fr": [
    [
      "Expliquez le dispositif Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "Expliquez le dispositif Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "Expliquez le dispositif Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "Expliquez le dispositif Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "Expliquez le dispositif Full‐Matrix?",
      "Full-Matrix"
    ]
  ],
  "es": [
    [
      "Explica el arreglo Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "Explica el arreglo Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "Explica el arreglo Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "Explica el arreglo Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "Explica el arreglo Full‐Matrix?",
      "Full-Matrix"
    ]
  ],
  "de": [
    [
      "Erkläre die Anordnung Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "Erkläre die Anordnung Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "Erkläre die Anordnung Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "Erkläre die Anordnung Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "Erkläre die Anordnung Full‐Matrix?",
      "Full-Matrix"
    ]
  ],
  "it": [
    [
      "Spiega la configurazione Pole‑Dipole?",
      "Pole-Dipole"
    ],
    [
      "Spiega la configurazione Pole–Pole?",
      "Pole-Pole"
    ],
    [
      "Spiega la configurazione Wenner—Beta?",
      "Wenner-Beta"
    ],
    [
      "Spiega la configurazione Wenner−Gamma?",
      "Wenner-Gamma"
    ],
    [
      "Spiega la configurazione Full‐Matrix?",
      "Full-Matrix"
    ]
  ]
}
app = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
    page.goto(app)
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    assert page.locator('#bootPct').text_content().strip() == '100%'
    page.evaluate("enterApp('new_gps'); HELP.set({on:false})")
    for lang, questions in ASK.items():
        page.evaluate("l=>setLanguage(l)",lang)
        for width in (390,1366):
            page.set_viewport_size({'width':width,'height':844})
            for question, name in questions:
                assert page.evaluate("""([q,k])=>{
                    const answer=x=>ERT_AI_VOICE.generateAnswer(x).html;
                    const expected=answer(k);
                    return !!expected && expected===answer(q);
                }""",[question,name]), (lang,width,question)
    browser.close()
