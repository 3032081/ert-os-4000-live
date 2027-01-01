
// ---- added by apps/ios/scripts/configure-ios.mjs ----

/// Keeps the page clear of the clock, the camera and the line at the bottom of the screen: the page asks for no edge-to-edge
/// drawing, so without this its top row would stand under the clock.
class ErtWindowController: UIViewController {
    private let page = ErtViewController()
    override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = UIColor(red: 5 / 255, green: 10 / 255, blue: 20 / 255, alpha: 1)
        addChild(page)
        page.view.translatesAutoresizingMaskIntoConstraints = false
        view.addSubview(page.view)
        let safe = view.safeAreaLayoutGuide
        NSLayoutConstraint.activate([
            page.view.topAnchor.constraint(equalTo: safe.topAnchor), page.view.bottomAnchor.constraint(equalTo: safe.bottomAnchor),
            page.view.leadingAnchor.constraint(equalTo: safe.leadingAnchor), page.view.trailingAnchor.constraint(equalTo: safe.trailingAnchor)
        ])
        page.didMove(toParent: self)
    }
}

/// The page of the program. Capacitor already keeps the page on our own files and opens other addresses in the system browser.
class ErtViewController: CAPBridgeViewController {
#if ERT_TEST && targetEnvironment(simulator)
    // Only in the simulator build of the automatic test (the workflow sets ERT_TEST): runs the script given in ERT_TEST_SCRIPT
    // and writes its answer into the Documents folder of the app. Every other build does not contain this block.
    private var started = false

    override func capacitorDidLoad() {
        NSLog("ERT_TEST: window loaded")
        guard ProcessInfo.processInfo.environment["ERT_TEST_SCRIPT"] != nil else { return }
        let collect = """
        window.__ertErrors = []; window.__ertNet = 0;
        (() => {
          const add = t => { t = String(t); if (/Failed to load resource|Failed to fetch|Load failed|Offline tile unavailable|The network connection was lost/.test(t)) window.__ertNet++; else window.__ertErrors.push(t.slice(0, 300)); };
          addEventListener('error', e => { if (e.message) add(e.message + ' @' + (e.filename || '') + ':' + e.lineno); else if (e.target && (e.target.src || e.target.href)) { const u = e.target.src || e.target.href; if (u.startsWith(location.origin)) add('file failed: ' + u); else window.__ertNet++; } }, true);
          addEventListener('unhandledrejection', e => add('rejection: ' + ((e.reason && e.reason.message) || e.reason)));
          const old = console.error; console.error = (...a) => { add('console.error: ' + a.map(x => (x && x.message) || x).join(' ')); old.apply(console, a); };
        })();
        """
        webView?.configuration.userContentController.addUserScript(WKUserScript(source: collect, injectionTime: .atDocumentStart, forMainFrameOnly: true))
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        NSLog("ERT_TEST: window shown")
        if !started { started = true; waitForPage() }
    }

    private func waitForPage() {
        let env = ProcessInfo.processInfo.environment
        guard let body = env["ERT_TEST_SCRIPT"], let web = webView else { NSLog("ERT_TEST: no script or no page"); return }
        let out = NSHomeDirectory() + "/Documents/ert-test.json"
        web.evaluateJavaScript("document.readyState === 'complete' && typeof S === 'object'") { ready, error in
            let state = "\(Date()) url=\(web.url?.absoluteString ?? "none") loading=\(web.isLoading) progress=\(web.estimatedProgress) ready=\(String(describing: ready)) error=\(error?.localizedDescription ?? "none")"
            NSLog("ERT_TEST: %@", state)
            try? state.write(toFile: out + ".state", atomically: true, encoding: .utf8)
            guard (ready as? Bool) == true else {
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { self.waitForPage() }
                return
            }
            web.callAsyncJavaScript(body, arguments: ["step": env["ERT_TEST_STEP"] ?? "", "lang": env["ERT_TEST_LANG"] ?? "ar"], in: nil, in: .page) { result in
                var text = ""
                switch result {
                case .success(let value): text = value as? String ?? "{\"fail\":\"no answer\"}"
                case .failure(let error):
                    let why = (error as NSError).userInfo["WKJavaScriptExceptionMessage"] as? String ?? error.localizedDescription
                    text = String(data: (try? JSONSerialization.data(withJSONObject: ["fail": why])) ?? Data(), encoding: .utf8) ?? ""
                }
                try? text.write(toFile: out, atomically: true, encoding: .utf8)
            }
        }
    }
#endif
}
