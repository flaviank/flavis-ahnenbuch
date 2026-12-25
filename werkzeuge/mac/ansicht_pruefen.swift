// Prüft stammbaum.html in Safari-Technik (WebKit), auch bei ausgeschaltetem Bildschirm.
//   swiftc -O werkzeuge/mac/ansicht_pruefen.swift -o /tmp/pruefen
//   /tmp/pruefen <seite.html> <bild.png oder -> <test.js> [Breite, sonst 390]
// Zeichentakt und Größenmessung sind ersetzt, daher sind Tempo-Messungen hiermit nicht aussagekräftig.
// Dafür den Block addUserScript weglassen und bei eingeschaltetem Bildschirm messen.
// CSS-Übergänge stehen ohne Bildschirm still: für Bilder in einer Kopie der Seite abschalten.
import AppKit
import WebKit
let args = CommandLine.arguments, file = URL(fileURLWithPath: args[1]), shot = args.count > 2 ? args[2] : ""
let js = try! String(contentsOfFile: args[3], encoding: .utf8)
class D: NSObject, WKNavigationDelegate {
  func webView(_ w: WKWebView, didFinish n: WKNavigation!) {
    DispatchQueue.main.asyncAfter(deadline: .now() + 1) {
      w.callAsyncJavaScript(js, arguments: [:], in: nil, in: .page) { r in
        switch r { case .success(let v): print(v as? String ?? "\(v)"); case .failure(let e): print("FEHLER", e) }
        if shot == "-" { exit(0) }
        w.takeSnapshot(with: nil) { i, _ in
          if let t = i?.tiffRepresentation, let p = NSBitmapImageRep(data: t)?.representation(using: .png, properties: [:]) { try? p.write(to: URL(fileURLWithPath: shot)) }
          exit(0)
        }
      }
    }
  }
}
let app = NSApplication.shared; app.setActivationPolicy(.accessory)
let c = WKWebViewConfiguration(); c.websiteDataStore = .nonPersistent()
c.userContentController.addUserScript(WKUserScript(source: """
{const mc=new MessageChannel(),jobs=[];mc.port1.onmessage=()=>{const f=jobs.shift();if(f)f()};const soon=window.__soon=f=>{jobs.push(f);mc.port2.postMessage(0)};
let n=0,t=0;const q=new Set(),ro=[];const look=()=>{for(const r of ro){const b=r.e.getBoundingClientRect(),j=b.width+'/'+b.height;if(j!==r.k){r.k=j;r.f([])}}};window.__look=look;
window.requestAnimationFrame=f=>{const i=++n;q.add(i);const due=performance.now()+4;const go=()=>{if(!q.has(i))return;if(performance.now()<due)return soon(go);q.delete(i);f(performance.now())};soon(go);return i};window.cancelAnimationFrame=i=>q.delete(i);
window.__S=ms=>new Promise(r=>{const e=performance.now()+ms;const go=()=>{look();performance.now()<e?soon(go):r()};soon(go)});
window.ResizeObserver=class{constructor(f){this.f=f}observe(e){ro.push({e,f:this.f,k:''})}disconnect(){}unobserve(){}}}
""", injectionTime: .atDocumentStart, forMainFrameOnly: true))
let win = NSWindow(contentRect: NSRect(x: 60, y: 60, width: args.count > 4 ? Double(args[4])! : 390, height: 760), styleMask: [.titled], backing: .buffered, defer: false)
let web = WKWebView(frame: win.contentView!.bounds, configuration: c), d = D(); web.navigationDelegate = d
win.contentView!.addSubview(web); win.level = .floating; win.orderFrontRegardless()
web.loadFileURL(URL(string: file.absoluteString + "#karte/1")!, allowingReadAccessTo: file.deletingLastPathComponent())
DispatchQueue.main.asyncAfter(deadline: .now() + 28) { print("ZEIT UM"); exit(1) }
app.run()
