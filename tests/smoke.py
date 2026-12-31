"""Regression check for ERT OS 4000. Run from any folder: python3 tests/smoke.py
Needs Python Playwright with Chromium. The map library, network and serial port are replaced by stand-ins,
so it does not prove real map tiles, GPS, Google sign-in or a real microcontroller. Exit code 1 = something failed."""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
SIZES = [(1280, 720), (1366, 768), (1920, 1080), (400, 800), (390, 844)]
WINDOWS = [
    'S:home', 'S:ctl', 'S:lang', 'S:scan', 'S:screen', 'S:maps', 'S:sound', 'S:help', 'S:arrays', 'S:compat', 'S:ai_voice_cfg', 'S:google',
    'S:time', 'S:lock', 'S:offline', 'S:tools', 'mcu', 'manual', 'g_account', 'saved_pins',
    'save_pin', 'files', 'ai_report', 'csv_read', 'grid', 'rc', 'tbl', 'crv',
    'about', 'safe', 'update', 'power', 'tomo', 'save_name',
]
MAP = r"""(()=>{const V={getContainer:()=>document.getElementById('map'),getCanvas:()=>document.createElement('canvas'),getElement:()=>document.createElement('div'),project:()=>({x:100,y:100}),unproject:()=>({lng:31,lat:31}),getZoom:()=>15,getPitch:()=>0,getBearing:()=>0,getLngLat:()=>({lng:31,lat:31}),getCenter:()=>({lng:31,lat:31}),getSource:()=>undefined,getLayer:()=>undefined};
class C{constructor(){return P}} const P=new Proxy({},{get:(t,k)=>k==='then'||typeof k==='symbol'?undefined:(V[k]||(()=>P))});window.maplibregl=new Proxy({},{get:()=>C});})();window.qrcode=()=>({addData(){},make(){},createSvgTag:()=>'',createImgTag:()=>''});"""
GEO = """Object.defineProperty(navigator,'geolocation',{value:{clearWatch(){},watchPosition(a,b){window._ok=()=>a({coords:{latitude:30.05,longitude:31.23,accuracy:4}});return 1}}})"""
SER = """window.sent=[];Object.defineProperty(navigator,'serial',{value:{getPorts:()=>Promise.resolve([]),requestPort:()=>Promise.resolve({readable:{getReader:()=>({read:()=>new Promise(()=>{}),cancel(){},releaseLock(){}})},writable:{getWriter:()=>({write(u){sent.push(new TextDecoder().decode(u));return Promise.resolve()},releaseLock(){}})},open(){return Promise.resolve()},close(){return Promise.resolve()},getInfo:()=>({usbVendorId:0x9999,usbProductId:1})})}});"""
DEAD = r"""(()=>{const o=new Set();for(const e of modalBody.querySelectorAll('[onclick],[onchange],[oninput]'))for(const a of ['onclick','onchange','oninput'])for(const f of (e.getAttribute(a)||'').matchAll(/(?<![.\w'"])([A-Za-z_]\w*)\s*\(/g)){if(['if','typeof','function'].includes(f[1]))continue;let t='';try{t=eval('typeof '+f[1])}catch(_){}if(t!=='function')o.add(f[1])}return [...o]})()"""
LEFT = r"""(()=>{const a=[],w=document.createTreeWalker(document.querySelector('.modal'),4);while(w.nextNode()){const e=w.currentNode;if(/[\u0600-\u06ff]/.test(e.data)&&e.parentElement.offsetParent&&e.parentElement.tagName!=='OPTION')a.push(e.data.trim())}document.querySelectorAll('.modal input').forEach(i=>{if(/[\u0600-\u06ff]/.test(i.value+i.placeholder)&&i.offsetParent)a.push(i.value||i.placeholder)});const m=document.querySelector('.modal'),r=m.getBoundingClientRect(),mb=document.getElementById('modalBody');const ttl=(document.getElementById('modalTitle')?.textContent||'').trim();return [a,r.top<-1||r.bottom>innerHeight+1||r.left<-1||r.right>innerWidth+1,mb.scrollWidth>mb.clientWidth+4,ttl]})()"""
MAIN = r"""(()=>{const a=[],w=document.createTreeWalker(document.body,4);while(w.nextNode()){const e=w.currentNode,p=e.parentElement;if(/[\u0600-\u06ff]/.test(e.data)&&!p.closest('script,style,[data-raw],.lang-pick,.lang-menu')&&p.getClientRects().length)a.push(e.data.trim())}return a})()"""
DOCK_OVERLAP = r"""(()=>{const g1=document.getElementById('btnLineToolsToggle').getBoundingClientRect(),g2=document.getElementById('btnTaskbarBelow').getBoundingClientRect();return !(g1.right<=g2.left+0.5||g2.right<=g1.left+0.5||g1.bottom<=g2.top+0.5||g2.bottom<=g1.top+0.5)})()"""
UI_SCALE_CHECK = r"""(()=>{const issues=[],W=innerWidth,H=innerHeight,hdr=document.getElementById('topHdr'),hr=hdr.getBoundingClientRect();
for(const el of hdr.querySelectorAll('button,.brand-txt b,.os-clock,.lang-btn')){if(!el.offsetParent)continue;const r=el.getBoundingClientRect();if(r.right>W+1||r.left<-1||r.bottom>hr.bottom+2)issues.push('hdr-out:'+(el.id||el.className));if(el.scrollWidth>el.clientWidth+2)issues.push('hdr-clip:'+(el.id||el.className))}
const g1=document.getElementById('btnLineToolsToggle').getBoundingClientRect(),g2=document.getElementById('btnTaskbarBelow').getBoundingClientRect();
if(!(g1.right<=g2.left+0.5||g2.right<=g1.left+0.5||g1.bottom<=g2.top+0.5||g2.bottom<=g1.top+0.5))issues.push('dock-overlap');
const pb=document.querySelector('.float-top .pill-bar');
if(pb&&pb.offsetParent){const pr=pb.getBoundingClientRect();for(const [nm,gr] of [['g1',g1],['g2',g2]]){if(Math.min(gr.right,pr.right)-Math.max(gr.left,pr.left)>2&&Math.min(gr.bottom,pr.bottom)-Math.max(gr.top,pr.top)>2)issues.push('dock-covers-pill:'+nm)}}
const ft=document.querySelector('footer');if(ft&&ft.offsetParent&&ft.getBoundingClientRect().bottom>H+2)issues.push('footer-cut');
return issues})()"""
SPLASH_OUT = r"""(()=>{const c=document.querySelector('.splash-card').getBoundingClientRect();return [...document.querySelectorAll('.splash-card *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&e.tagName!=='CANVAS'&&(r.right>c.right-2||r.left<c.left+2)}).map(e=>e.textContent.trim().slice(0,40))})()"""
# A question in the language of the screen and a text that its answer must hold
ASK = {
    'fr': [('Je cherche de l’or et du quartz à une profondeur de 15 m', '(profondeur 15 m'), ('Je cherche un vide à une profondeur de 20 m dans la roche', 'vides, grottes et tunnels (profondeur 20 m'),
           ('eau souterraine à 45 mètres', 'eau souterraine et aquifère (profondeur 45 m'), ('une faille, profondeur 30', 'fractures, failles et orientation de la roche (profondeur 30 m'), ('Expliquez le dispositif Pole-Pole', 'Étude du dispositif Pole-Pole'),
           ('Résumé du levé actuel', 'État de l’appareil'), ('Comparer tous les dispositifs', 'Guide rapide'), ('Résoudre les électrodes rouges et un RMS élevé', 'Entretien sur le terrain'),
           ('la sécurité et la tension', 'Sécurité électrique'), ('le microcontrôleur', 'Fenêtre des communications'), ('la fenêtre des communications', 'Fenêtre des communications'), ('Comment exporter vers RES2DINV et Surfer', 'Export et logiciels'), ('la police et la langue', 'Paramètres, polices'), ('quelle équation', 'Lois et équations')],
    'es': [('Busco oro y cuarzo a una profundidad de 15 m', '(profundidad 15 m'), ('Busco un hueco a una profundidad de 20 m en roca', 'huecos, cuevas y túneles (profundidad 20 m'),
           ('agua subterránea a 45 metros', 'agua subterránea y acuífero (profundidad 45 m'), ('una falla, profundidad 30', 'fracturas, fallas y dirección de la roca (profundidad 30 m'), ('Explique el arreglo Pole-Pole', 'Estudio del arreglo Pole-Pole'),
           ('Resumen del levantamiento actual', 'Estado del equipo'), ('Comparar todos los arreglos', 'Guía rápida'), ('Resolver electrodos rojos y RMS alto', 'Mantenimiento en campo'),
           ('la seguridad y la tensión', 'Seguridad eléctrica'), ('el microcontrolador', 'Ventana de comunicaciones'), ('la ventana de comunicaciones', 'Ventana de comunicaciones'), ('Cómo exportar a RES2DINV y Surfer', 'Exportación y programas'), ('la fuente y el idioma', 'Ajustes, fuentes'), ('qué ecuación', 'Leyes y ecuaciones')],
    'de': [('Ich suche Gold und Quarz in 15 m Tiefe', '(Tiefe 15 m'), ('Ich suche einen Hohlraum in 20 m Tiefe im Fels', 'Hohlräume, Höhlen und Tunnel (Tiefe 20 m'),
           ('Grundwasser in 45 Metern', 'Grundwasser und Grundwasserleiter (Tiefe 45 m'), ('eine Verwerfung, Tiefe 30', 'Klüfte, Verwerfungen und Gesteinsrichtung (Tiefe 30 m'), ('eine 2 m breite Höhle in 12 m Tiefe', '(Tiefe 12 m • Breite 2 m'),
           ('Kupfererz in 25 m', 'Metallerze und Sulfide (Tiefe 25 m'), ('Erklären Sie die Anordnung Pole-Pole', 'Studie der Anordnung Pole-Pole'),
           ('Zusammenfassung der aktuellen Messung', 'Zustand des Geräts'), ('Alle Anordnungen vergleichen', 'Kurzanleitung'), ('Rote Elektroden und hohen RMS beheben', 'Wartung im Feld'),
           ('Sicherheit und Spannung', 'Elektrische Sicherheit'), ('der Mikrocontroller', 'Fenster „Verbindungen“'), ('das Fenster Verbindungen', 'Fenster „Verbindungen“'), ('Wie exportiere ich nach RES2DINV und Surfer', 'Export und Auswerteprogramme'), ('Schrift und Sprache', 'Einstellungen, Schriften'), ('welche Gleichung', 'Gesetze und Gleichungen')],
    'tr': [('15 m derinlikte altın ve kuvars arıyorum', '(derinlik 15 m'), ('Kayada 20 m derinlikte boşluk arıyorum', 'boşluklar, mağaralar ve tüneller (derinlik 20 m'),
           ('45 metrede yeraltı suyu', 'yeraltı suyu ve akifer (derinlik 45 m'), ('fay, derinlik 30', 'kırıklar, faylar ve kaya yönü (derinlik 30 m'), ('12 m derinlikte 2 m genişliğinde mağara', '(derinlik 12 m • genişlik 2 m'),
           ('25 m derinlikte bakır cevheri', 'metal cevherleri ve sülfürler (derinlik 25 m'), ('Pole-Pole dizilimini açıkla', 'Pole-Pole dizilimi incelemesi'),
           ('Mevcut tarama özeti', 'Cihazın ve mevcut'), ('Şu anki tarama', 'Cihazın ve mevcut'), ('Tüm dizilimleri karşılaştır', 'kısa kılavuz'), ('Kırmızı elektrotları ve yüksek RMS değerini düzelt', 'Saha bakımı'),
           ('güvenlik ve gerilim', 'Elektrik güvenliği'), ('mikrodenetleyici', 'Bağlantılar penceresi'), ('bağlantılar penceresi', 'Bağlantılar penceresi'), ('RES2DINV ve Surfer için nasıl dışa aktarırım', 'Dışa aktarma ve analiz'), ('yazı tipi ve dil', 'Ayarlar, yazı tipleri'), ('hangi denklem', 'jeofizik yasaları ve denklemleri')],
    'ru': [('Ищу золото и кварц на глубине 15 м', '(глубина 15 м'), ('Ищу пустоту на глубине 20 м в скале', 'пустоты, пещеры и туннели (глубина 20 м'), ('подземные воды на 45 метрах', 'подземные воды и водоносный горизонт (глубина 45 м'),
           ('разлом, глубина 30', 'трещины, разломы и направление пород (глубина 30 м'), ('пещера шириной 2 м на глубине 12 м', '(глубина 12 м • ширина 2 м'), ('медная руда на 25,5 м', 'металлические руды и сульфиды (глубина 25.5 м'),
           ('Объясните установку Pole-Pole', 'Обзор установки Pole-Pole'), ('установка Шлюмберже', 'Обзор установки Wenner-Schlumberger'), ('Сводка текущей съёмки', 'Состояние прибора'), ('Моя съёмка сейчас', 'Состояние прибора'), ('Сравнить все установки', 'Краткое руководство'),
           ('Устранить красные электроды и высокий RMS', 'Обслуживание в поле'), ('безопасность и напряжение', 'Электробезопасность'), ('микроконтроллер', 'Окно связи'), ('окно связи', 'Окно связи'), ('Как экспортировать в RES2DINV и Surfer', 'Экспорт и программы'), ('шрифт и язык', 'Настройки, шрифты'), ('какое уравнение', 'законы и уравнения')],
    'zh': [('寻找 15 m 深处的金和石英', '（深度 15 m'), ('在岩石中寻找20米深的空洞', '空洞、洞穴与隧道（深度 20 m'), ('地下水，深度45米', '地下水与含水层（深度 45 m'), ('断层，深度30', '裂隙、断层与岩石走向（深度 30 m'),
           ('12米深、2米宽的洞穴', '（深度 12 m • 宽度 2 m'), ('洞穴宽2米，深12米', '（深度 12 m • 宽度 2 m'), ('25米深的铜矿', '金属矿与硫化物（深度 25 m'), ('讲解 Pole-Pole 装置', 'Pole-Pole 装置说明'), ('温纳贝塔阵列', 'Wenner-Beta 装置说明'),
           ('当前测量摘要', '设备与当前测量状态'), ('我的测量现状', '设备与当前测量状态'), ('比较所有阵列', '装置选择速查'), ('比较所有装置', '装置选择速查'), ('解决红色电极和 RMS 过高', '野外维护'), ('安全和电压', '电气安全'), ('微控制器', '通信窗口'), ('通信窗口', '通信窗口'), ('如何导出到 RES2DINV 和 Surfer', '导出与分析软件'), ('字体和语言', '设置、字体'), ('用什么公式', '定律与公式')],
    'ja': [('深さ 15 m の金と石英を探したい', '(深度 15 m'), ('岩盤の深さ20メートルにある空洞を探したい', '空洞・洞窟・トンネル (深度 20 m'), ('地下水、深度45m', '地下水と帯水層 (深度 45 m'), ('断層、深さ30', '割れ目・断層・岩石の方向 (深度 30 m'),
           ('深さ12m、幅2mの洞窟', '(深度 12 m • 幅 2 m'), ('幅は2メートル、深さは12メートルのトンネル', '(深度 12 m • 幅 2 m'), ('深さ25mの銅鉱石', '金属鉱石と硫化物 (深度 25 m'), ('Pole-Pole 配置を説明して', 'Pole-Pole 配置の解説'), ('ウェンナーベータ配置', 'Wenner-Beta 配置の解説'), ('ポール・ダイポール', 'Pole-Dipole (Fwd + Rev) 配置の解説'),
           ('現在の測定のまとめ', '機器と現在の測定の状態'), ('今の測定の状態', '機器と現在の測定の状態'), ('すべての配置を比較', '配置の選び方'), ('赤い電極と高い RMS を解決', '現場での保守'), ('安全と電圧', '電気の安全'), ('マイコン', '通信ウィンドウ'), ('通信ウィンドウ', '通信ウィンドウ'), ('RES2DINV と Surfer への出力方法', '出力と解析ソフト'), ('どの形式で書き出せますか', '出力と解析ソフト'), ('フォントと言語', '設定・フォント'), ('どの式を使いますか', '法則と式')],
    'ko': [('깊이 15 m의 금과 석영을 찾고 싶어요', '(깊이 15 m'), ('암반에서 깊이 20미터의 공동을 찾고 싶어요', '공동, 동굴, 터널 (깊이 20 m'), ('지하수, 깊이 45m', '지하수와 대수층 (깊이 45 m'), ('단층, 깊이 30', '균열, 단층, 암석 방향 (깊이 30 m'),
           ('깊이 12m, 폭 2m 동굴', '(깊이 12 m • 폭 2 m'), ('폭이 2미터이고 깊이는 12미터인 터널', '(깊이 12 m • 폭 2 m'), ('깊이 25m의 구리 광석', '금속 광석과 황화물 (깊이 25 m'), ('Pole-Pole 배열을 설명해 주세요', 'Pole-Pole 배열 해설'), ('웨너 베타 배열', 'Wenner-Beta 배열 해설'), ('폴-다이폴', 'Pole-Dipole (Fwd + Rev) 배열 해설'),
           ('현재 측정 요약', '장치와 현재 측정 상태'), ('지금 내 측정', '장치와 현재 측정 상태'), ('모든 배열 비교', '배열 선택 간단 안내'), ('빨간 전극과 높은 RMS 해결', '현장 정비'), ('안전과 전압', '전기 안전'), ('마이크로컨트롤러', '통신 창'), ('통신 창', '통신 창'), ('RES2DINV와 Surfer로 내보내는 방법', '내보내기와 분석 프로그램'), ('지금 보고서를 인쇄', '내보내기와 분석 프로그램'), ('글꼴과 언어', '설정, 글꼴'), ('어떤 공식을 쓰나요', '법칙과 공식')],
    'pt': [('Procuro ouro e quartzo a uma profundidade de 15 m', '(profundidade 15 m'), ('Procuro um vazio a 20 metros de profundidade em rocha', 'vazios, cavernas e túneis (profundidade 20 m'), ('água subterrânea a 45 metros', 'água subterrânea e aquífero (profundidade 45 m'), ('uma falha, profundidade 30', 'fraturas, falhas e direção da rocha (profundidade 30 m'),
           ('caverna de 2 m de largura a 12 m de profundidade', '(profundidade 12 m • largura 2 m'), ('um túnel com largura de 2 metros e profundidade de 12 metros', '(profundidade 12 m • largura 2 m'), ('minério de cobre a 25 m', 'minérios metálicos e sulfetos (profundidade 25 m'), ('Explique o arranjo Pole-Pole', 'Estudo do arranjo Pole-Pole'), ('arranjo polo-dipolo', 'Estudo do arranjo Pole-Dipole (Fwd + Rev)'),
           ('Resumo do levantamento atual', 'Estado do equipamento'), ('como está meu levantamento', 'Estado do equipamento'), ('Comparar todos os arranjos', 'Guia rápido'), ('qual é o melhor arranjo', 'Guia rápido'), ('Resolver eletrodos vermelhos e RMS alto', 'Manutenção em campo'), ('Resolver falhas', 'Manutenção em campo'), ('a trava de falha', 'Manutenção em campo'), ('falha de contato', 'Manutenção em campo'),
           ('segurança e tensão', 'Segurança elétrica'), ('o microcontrolador', 'Janela de comunicações'), ('a janela de comunicações', 'Janela de comunicações'), ('Como exportar para RES2DINV e Surfer', 'Exportação e programas'), ('imprimir o relatório', 'Exportação e programas'), ('a fonte e o idioma', 'Configurações, fontes'), ('qual equação', 'Leis e equações')],
    'it': [("Cerco oro e quarzo a una profondità di 15 m", '(profondità 15 m'), ('Cerco un vuoto a 20 metri di profondità nella roccia', 'vuoti, grotte e gallerie (profondità 20 m'), ("l'acqua di falda a 45 metri", 'acqua di falda e acquifero (profondità 45 m'), ('una faglia, profondità 30', 'fratture, faglie e direzione della roccia (profondità 30 m'),
           ('una grotta larga 2 m a 12 m di profondità', '(profondità 12 m • larghezza 2 m'), ('una galleria con larghezza di 2 metri e profondità di 12 metri', '(profondità 12 m • larghezza 2 m'), ('minerale di rame a 25,5 m', 'minerali metallici e solfuri (profondità 25.5 m'), ('Spiega la configurazione Pole-Pole', 'Studio della configurazione Pole-Pole'), ('configurazione polo-dipolo', 'Studio della configurazione Pole-Dipole (Fwd + Rev)'),
           ('Riepilogo del rilievo attuale', 'Stato dello strumento'), ('come va il mio rilievo', 'Stato dello strumento'), ('Confronta tutte le configurazioni', 'Guida rapida'), ('qual è la configurazione migliore', 'Guida rapida'), ('Risolvi elettrodi rossi e RMS alto', 'Manutenzione in campo'), ('Risolvi i guasti', 'Manutenzione in campo'), ('il blocco guasto', 'Manutenzione in campo'),
           ('sicurezza e tensione', 'Sicurezza elettrica'), ('il microcontrollore', 'Finestra delle comunicazioni'), ('la finestra delle comunicazioni', 'Finestra delle comunicazioni'), ('Come esporto per RES2DINV e Surfer', 'Esportazione e programmi'), ('stampare il rapporto', 'Esportazione e programmi'), ('il carattere e la lingua', 'Impostazioni, caratteri'), ("quale equazione", 'Leggi ed equazioni')],
    'nl': [('Ik zoek goud en kwarts op een diepte van 15 m', '(diepte 15 m'), ('Ik zoek een holte op 20 meter diepte in gesteente', 'holten, grotten en tunnels (diepte 20 m'), ('grondwater op 45 meter', 'grondwater en watervoerende laag (diepte 45 m'), ('een breuk, diepte 30', 'spleten, breuken en richting van het gesteente (diepte 30 m'),
           ('een grot van 2 m breed op 12 m diepte', '(diepte 12 m • breedte 2 m'), ('een tunnel met een breedte van 2 meter en een diepte van 12 meter', '(diepte 12 m • breedte 2 m'), ('kopererts op 25,5 m', 'metaalertsen en sulfiden (diepte 25.5 m'), ('Leg de opstelling Pole-Pole uit', 'Studie van de opstelling Pole-Pole'), ('opstelling pool-dipool', 'Studie van de opstelling Pole-Dipole (Fwd + Rev)'),
           ('Overzicht van de huidige meting', 'Toestand van het apparaat'), ('hoe gaat mijn meting', 'Toestand van het apparaat'), ('Alle opstellingen vergelijken', 'Korte gids'), ('wat is de beste opstelling', 'Korte gids'), ('Rode elektroden en hoge RMS oplossen', 'Onderhoud in het veld'), ('Storingen oplossen', 'Onderhoud in het veld'), ('de storingsvergrendeling', 'Onderhoud in het veld'),
           ('veiligheid en spanning', 'Elektrische veiligheid'), ('de microcontroller', 'Venster Verbindingen'), ('het venster Verbindingen', 'Venster Verbindingen'), ('Hoe exporteer ik naar RES2DINV en Surfer', 'Export en analyseprogramma'), ('het rapport afdrukken', 'Export en analyseprogramma'), ('het lettertype en de taal', 'Instellingen, lettertypen'), ('welke vergelijking', 'geofysische wetten en vergelijkingen'), ('de wet van Ohm', 'geofysische wetten en vergelijkingen')],
    'pl': [('Szukam złota i kwarcu na głębokości 15 m', '(głębokość 15 m'), ('Szukam pustki na głębokości 20 metrów w skale', 'pustki, jaskinie i tunele (głębokość 20 m'), ('wody podziemne na 45 metrach', 'wody podziemne i warstwa wodonośna (głębokość 45 m'), ('uskok, głębokość 30', 'spękania, uskoki i kierunek skał (głębokość 30 m'),
           ('jaskinia o szerokości 2 m na głębokości 12 m', '(głębokość 12 m • szerokość 2 m'), ('tunel, szerokość 2 metry, głębokość 12 metrów', '(głębokość 12 m • szerokość 2 m'), ('ruda miedzi na 25,5 m', 'rudy metali i siarczki (głębokość 25.5 m'), ('zakopane mury na głębokości 4 m', 'zakopane komory, mury i budowle (głębokość 4 m'), ('Objaśnij układ Pole-Pole', 'Omówienie układu Pole-Pole'), ('układ biegun-dipol', 'Omówienie układu Pole-Dipole (Fwd + Rev)'), ('układ Wennera beta', 'Omówienie układu Wenner-Beta'),
           ('Podsumowanie bieżącego pomiaru', 'Stan urządzenia'), ('jaki jest mój pomiar', 'Stan urządzenia'), ('Porównaj wszystkie układy', 'Krótki przewodnik'), ('jaki jest najlepszy układ', 'Krótki przewodnik'), ('Napraw czerwone elektrody i wysoki RMS', 'Konserwacja w terenie'), ('Rozwiąż usterki', 'Konserwacja w terenie'), ('blokada usterki', 'Konserwacja w terenie'),
           ('bezpieczeństwo i napięcie', 'Bezpieczeństwo elektryczne'), ('mikrokontroler', 'Okno łączności'), ('okno łączności', 'Okno łączności'), ('Jak eksportować do RES2DINV i Surfer', 'Eksport i programy'), ('wydrukować raport', 'Eksport i programy'), ('czcionka i język', 'Ustawienia, czcionki'), ('jakie równanie', 'prawa i równania'), ('prawo Ohma', 'prawa i równania')],
    'vi': [('Tôi muốn tìm vàng và thạch anh ở độ sâu 15 m', '(độ sâu 15 m'), ('Tôi muốn tìm hốc rỗng ở độ sâu 20 mét trong đá', 'hốc rỗng, hang và đường hầm (độ sâu 20 m'), ('nước ngầm ở 45 mét', 'nước ngầm và tầng chứa nước (độ sâu 45 m'), ('đứt gãy, độ sâu 30', 'khe nứt, đứt gãy và hướng đá (độ sâu 30 m'),
           ('hang rộng 2 m ở độ sâu 12 m', '(độ sâu 12 m • rộng 2 m'), ('đường hầm, chiều rộng 2 mét, độ sâu 12 mét', '(độ sâu 12 m • rộng 2 m'), ('quặng đồng ở 25,5 m', 'quặng kim loại và sunfua (độ sâu 25.5 m'), ('tường bị vùi sâu 4 m', 'buồng, tường và công trình bị vùi (độ sâu 4 m'), ('Giải thích hệ điện cực Pole-Pole', 'Tìm hiểu hệ điện cực Pole-Pole'), ('hệ điện cực cực - lưỡng cực', 'Tìm hiểu hệ điện cực Pole-Dipole (Fwd + Rev)'), ('hệ Wenner beta', 'Tìm hiểu hệ điện cực Wenner-Beta'),
           ('Tóm tắt khảo sát hiện tại', 'Trạng thái thiết bị'), ('Khảo sát của tôi lúc này', 'Trạng thái thiết bị'), ('So sánh mọi hệ điện cực', 'Hướng dẫn nhanh'), ('hệ điện cực nào tốt nhất', 'Hướng dẫn nhanh'), ('Xử lý điện cực đỏ và RMS cao', 'Bảo trì thực địa'), ('Xử lý sự cố', 'Bảo trì thực địa'), ('khóa sự cố', 'Bảo trì thực địa'),
           ('an toàn và điện áp', 'An toàn điện'), ('vi điều khiển', 'Cửa sổ kết nối'), ('cửa sổ kết nối', 'Cửa sổ kết nối'), ('Làm sao xuất sang RES2DINV và Surfer', 'Xuất và chương trình'), ('in báo cáo', 'Xuất và chương trình'), ('phông chữ và ngôn ngữ', 'Cài đặt, phông chữ'), ('phương trình nào', 'định luật và phương trình'), ('định luật Ohm', 'định luật và phương trình')],
    'uk': [('Шукаю золото й кварц на глибині 15 м', '(глибина 15 м'), ('Шукаю порожнину на глибині 20 метрів у скелі', 'порожнини, печери й тунелі (глибина 20 м'), ('підземні води на 45 метрах', 'підземні води й водоносний горизонт (глибина 45 м'), ('розлом, глибина 30', 'тріщини, розломи й напрямок порід (глибина 30 м'),
           ('печера завширшки 2 м на глибині 12 м', '(глибина 12 м • ширина 2 м'), ('тунель, ширина 2 метри, глибина 12 метрів', '(глибина 12 м • ширина 2 м'), ('мідна руда на 25,5 м', 'металеві руди й сульфіди (глибина 25.5 м'), ('поховані стіни на глибині 4 м', 'поховані камери, стіни й споруди (глибина 4 м'), ('Поясніть установку Pole-Pole', 'Огляд установки Pole-Pole'), ('установка полюс-диполь', 'Огляд установки Pole-Dipole (Fwd + Rev)'), ('установка Веннера бета', 'Огляд установки Wenner-Beta'), ('установка Шлюмберже', 'Огляд установки Wenner-Schlumberger'),
           ('Підсумок поточної зйомки', 'Стан пристрою'), ('Моя зйомка зараз', 'Стан пристрою'), ('Порівняти всі установки', 'Короткий посібник'), ('яка найкраща установка', 'Короткий посібник'), ('Усунути червоні електроди й високий RMS', 'Обслуговування в полі'), ('Усунути несправності', 'Обслуговування в полі'), ('аварійне блокування', 'Обслуговування в полі'),
           ('безпека й напруга', 'Електробезпека'), ('мікроконтролер', 'Вікно зв’язку'), ('вікно зв’язку', 'Вікно зв’язку'), ('Як експортувати в RES2DINV і Surfer', 'Експорт і програми'), ('надрукувати звіт', 'Експорт і програми'), ('шрифт і мова', 'Налаштування, шрифти'), ('яке рівняння', 'закони й рівняння'), ("закон Ома", 'закони й рівняння')],
    'id': [('Saya mencari emas dan kuarsa pada kedalaman 15 m', '(kedalaman 15 m'), ('Saya mencari rongga pada kedalaman 20 meter di batuan', 'rongga, gua, dan terowongan (kedalaman 20 m'), ('air tanah pada 45 meter', 'air tanah dan akuifer (kedalaman 45 m'), ('sesar, kedalaman 30', 'rekahan, sesar, dan arah batuan (kedalaman 30 m'),
           ('gua selebar 2 m pada kedalaman 12 m', '(kedalaman 12 m • lebar 2 m'), ('terowongan dengan lebar 2 meter dan kedalaman 12 meter', '(kedalaman 12 m • lebar 2 m'), ('bijih tembaga pada 25,5 m', 'bijih logam dan sulfida (kedalaman 25.5 m'), ('dinding terkubur sedalam 4 m', 'ruang, dinding, dan bangunan terkubur (kedalaman 4 m'), ('Jelaskan konfigurasi Pole-Pole', 'Studi konfigurasi Pole-Pole'), ('konfigurasi kutub-dipol', 'Studi konfigurasi Pole-Dipole (Fwd + Rev)'), ('konfigurasi Wenner beta', 'Studi konfigurasi Wenner-Beta'),
           ('Ringkasan survei saat ini', 'Keadaan alat'), ('bagaimana survei saya', 'Keadaan alat'), ('Bandingkan semua konfigurasi', 'Panduan singkat'), ('konfigurasi apa yang terbaik', 'Panduan singkat'), ('Atasi elektroda merah dan RMS tinggi', 'Perawatan lapangan'), ('Atasi gangguan', 'Perawatan lapangan'), ('kunci gangguan', 'Perawatan lapangan'),
           ('keamanan dan tegangan', 'Keamanan listrik'), ('mikrokontroler', 'Jendela komunikasi'), ('jendela komunikasi', 'Jendela komunikasi'), ('Bagaimana cara mengekspor ke RES2DINV dan Surfer', 'Ekspor dan program'), ('mencetak laporan', 'Ekspor dan program'), ('huruf dan bahasa', 'Pengaturan, huruf'), ('persamaan apa', 'Hukum dan persamaan'), ('hukum Ohm', 'Hukum dan persamaan')],
    'el': [('Θέλω να βρω χρυσό και χαλαζία σε βάθος 15 m', '(βάθος 15 m'), ('Θέλω να βρω κενό σε βάθος 20 μέτρα σε βράχο', 'κοιλότητες, σπήλαια και σήραγγες (βάθος 20 m'), ('υπόγεια ύδατα στα 45 μέτρα', 'υπόγεια ύδατα και υδροφορέας (βάθος 45 m'), ('ρήγμα, βάθος 30', 'ρωγμές, ρήγματα και κατεύθυνση πετρωμάτων (βάθος 30 m'),
           ('σπήλαιο πλάτους 2 m σε βάθος 12 m', '(βάθος 12 m • πλάτος 2 m'), ('σήραγγα, πλάτος 2 μέτρα, βάθος 12 μέτρα', '(βάθος 12 m • πλάτος 2 m'), ('μετάλλευμα χαλκού στα 25,5 m', 'μεταλλικά ορυκτά και σουλφίδια (βάθος 25.5 m'), ('θαμμένοι τοίχοι σε βάθος 4 m', 'θαμμένοι θάλαμοι, τοίχοι και κατασκευές (βάθος 4 m'), ('Εξήγησε τη διάταξη Pole-Pole', 'Μελέτη της διάταξης Pole-Pole'), ('διάταξη πόλου-διπόλου', 'Μελέτη της διάταξης Pole-Dipole (Fwd + Rev)'), ('διάταξη Wenner βήτα', 'Μελέτη της διάταξης Wenner-Beta'), ('διάταξη Σλουμπερζέ', 'Μελέτη της διάταξης Wenner-Schlumberger'),
           ('Σύνοψη τρέχουσας σάρωσης', 'Κατάσταση συσκευής'), ('Η σάρωσή μου τώρα', 'Κατάσταση συσκευής'), ('Σύγκριση όλων των διατάξεων', 'Γρήγορος οδηγός'), ('ποια διάταξη είναι καλύτερη', 'Γρήγορος οδηγός'), ('Επίλυση κόκκινων ηλεκτροδίων και υψηλού RMS', 'Συντήρηση πεδίου'), ('Επίλυση βλαβών', 'Συντήρηση πεδίου'), ('κλείδωμα βλάβης', 'Συντήρηση πεδίου'),
           ('ασφάλεια και τάση', 'Ηλεκτρική ασφάλεια'), ('μικροελεγκτής', 'Παράθυρο επικοινωνιών'), ('επικοινωνίες', 'Παράθυρο επικοινωνιών'), ('Πώς εξάγω σε RES2DINV και Surfer', 'Εξαγωγή και προγράμματα'), ('εκτύπωση αναφοράς', 'Εξαγωγή και προγράμματα'), ('γραμματοσειρά και γλώσσα', 'Ρυθμίσεις, γραμματοσειρές'), ('ποια εξίσωση', 'νόμοι και εξισώσεις'), ('νόμος του Ohm', 'νόμοι και εξισώσεις')],
}
# words of the voice page that are written the same in English
SAME = {'es': ['⚖️ Natural'], 'pt': ['⚖️ Natural']}
bad = []


def check(name, ok, info=''):
    print('ok  ' if ok else 'FAIL', name, '' if ok else info, flush=True)
    if not ok:
        bad.append(name)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()

        async def new_page(w, h, lang):
            c = await b.new_context(viewport={'width': w, 'height': h})
            pg = await c.new_page()
            pg.er = []
            pg.on('pageerror', lambda e: pg.er.append(str(e)[:200]))
            pg.on('dialog', lambda d: asyncio.ensure_future(d.dismiss()))
            await pg.add_init_script(GEO)
            await pg.add_init_script(SER)

            async def route(r):
                u = r.request.url
                if 'maplibre-gl.js' in u:
                    await r.fulfill(body=MAP, content_type='text/javascript')
                elif u.startswith(('file:', 'data:', 'blob:')):
                    await r.continue_()
                else:
                    await r.abort()

            await pg.route('**/*', route)
            await pg.goto(APP)
            await pg.wait_for_function(
                "getComputedStyle(document.getElementById('splashActions')).display!='none'",
                timeout=30000,
            )
            if lang != 'ar':
                await pg.evaluate(f"setLanguage('{lang}')")
                await pg.wait_for_timeout(300)
            pg.splash_out = await pg.evaluate(SPLASH_OUT)
            await pg.evaluate("enterApp('new_gps')")
            await pg.wait_for_timeout(800)
            await pg.evaluate("_ok()")
            return pg

        # 1. Boot & DOCK grip non-overlap across all 5 desktop + phone sizes
        for w, h in SIZES:
            pg = await new_page(w, h, 'ar')
            ov = await pg.evaluate(DOCK_OVERLAP)
            check(f'opens at {w}x{h} (no errors, DOCK non-overlap)', not pg.er and not ov, (pg.er, f'dock_overlap={ov}'))
            await pg.context.close()

        # 2. Full scan + all 28 windows sweep in AR, EN, FR, ES, DE, TR & RU (including distinct non-empty #modalTitle & scanLocked)
        for lang in ('ar', 'en', 'fr', 'es', 'de', 'tr', 'ru', 'zh', 'ja', 'ko', 'pt', 'it', 'nl', 'pl', 'id', 'uk', 'vi', 'el'):
            pg = await new_page(1366, 768, lang)
            check(f'{lang}: start page stays inside its card', not pg.splash_out, pg.splash_out)
            await pg.evaluate("S.simSpeed=999;S.checking=false;startSurveyScan()")
            await pg.wait_for_timeout(900)
            check(f'{lang}: scan finishes', await pg.evaluate("S.readings.length>0&&!S.scanning"))
            if lang != 'ar':
                left_main = await pg.evaluate(MAIN)
                check(f'{lang}: main screen has no Arabic', not left_main, left_main[:8])
            nm = await pg.evaluate(r"""(()=>{ const loc=/[Mm]atrice compl|[Mm]atriz compl|Vollmatrix|[Tt]am matris|матриц|Шлюмберже|[Дд]иполь|[Dd]ip[oô]lo?-[Dd]ip|شلمبرجير|فينر|مصفوفة كاملة|المصفوفة الكاملة|ثنائي القطب/, t=[];
              for(const k of ['full_matrix','wenner','schlum','dipole','gradient','pole_dipole','pole_pole','reciprocal']) if(loc.test(ERT_LIBRARY.arrays[k].ar + ERT_LIBRARY.arrays[k].en)) t.push(k);
              const m = document.body.innerText.match(loc); if(m) t.push(m[0]); const r = L10N.html(buildAiReportHtml(getClientMeta(), runAiInterpretation())).match(loc); if(r) t.push('report:' + r[0]); return t })()""")
            check(f'{lang}: array names are English', not nm, nm)
            dg = await pg.evaluate(r"""(()=>{ const bad=[...document.querySelectorAll('input')].filter(e=>/^(number|date|time)$/.test(e.type)&&/^(ar|fa|ur)/.test(e.closest('[lang]').lang)).map(e=>e.id); if(/[\u0660-\u0669\u06f0-\u06f9]/.test(document.body.innerText)) bad.push('text');
              const i=document.createElement('input'); document.body.append(i); i.value='موقع ١٢'; i.dispatchEvent(new Event('input',{bubbles:true})); if(i.value!=='موقع 12') bad.push('typed'); i.remove(); return bad })()""")
            check(f'{lang}: digits are English', not dg, dg)
            if lang in ('ru', 'uk'):
                lat = await pg.evaluate(r"document.body.innerText.match(/\d ?(?:m|ms|cm|mA|mV)\b|Ω/g)||[]")
                check(f'{lang}: units are written in Cyrillic', not lat, lat[:8])
            check(f'{lang}: product name is not cut in the header', await pg.evaluate("(e=>e.scrollWidth<=e.clientWidth+1)(document.querySelector('.brand-txt'))"))
            if lang not in ('ar', 'en'):
                miss = await pg.evaluate(f"L10N.missing('{lang}')")
                if miss:
                    print(f'note {lang}: {len(miss)} phrases still show in English', miss[:5])
            await pg.evaluate("S.simSpeed=1;startSurveyScan();S.scanIdx=20")
            before = await pg.evaluate("[S.targetDepthM,S.count,S.arr,S.spacingVal]")
            await pg.evaluate("document.querySelector('[onclick^=setQuickDepth]').click();selCount.value='64';selCount.dispatchEvent(new Event('change',{bubbles:true}))")
            check(f'{lang}: depth and electrodes locked in a scan', before == await pg.evaluate("[S.targetDepthM,S.count,S.arr,S.spacingVal]") and await pg.evaluate("S.scanIdx>=20&&selCount.value==String(S.count)"))
            pos = "JSON.stringify([S.startLat,S.startLon,S.azDeg,S.shiftM,S.bendAmp,S.bendMode,S.electrodes.map(e=>[e.lat,e.lon])])"; was = await pg.evaluate(pos)
            await pg.evaluate("['stepAzimuth(5)','shiftWholeLine(1)','nudgeBend(1)',\"setBendMode('range')\",'snapStartToGps()'].forEach(f=>document.querySelector(`[onclick=\"${f}\"]`).click());snapStartToGps();applyStartAndEndPoints({lat:1,lon:1},{lat:1.001,lon:1});rngAz.value=10;rngAz.dispatchEvent(new Event('input',{bubbles:true}))")
            check(f'{lang}: the line cannot move in a scan', was == await pg.evaluate(pos) and await pg.evaluate("+rngAz.value===S.azDeg"))
            await pg.evaluate("S.simSpeed=999")
            await pg.wait_for_timeout(700)
            prev_title = ''
            for m in WINDOWS:
                await pg.evaluate(
                    f"S.settingsPage='{m[2:]}';openModal('settings')" if m[:2] == 'S:' else f"openModal('{m}')"
                )
                await pg.wait_for_timeout(200)
                left, out, xov, ttl = await pg.evaluate(LEFT)
                distinct = bool(ttl) and (ttl != prev_title)
                ok = (not out) and (not xov) and distinct and (not (lang != 'ar' and left))
                if m == 'crv':
                    cut = await pg.evaluate("[...modalBody.querySelectorAll('.curve-box canvas')].filter(c=>c.getBoundingClientRect().bottom>c.parentElement.getBoundingClientRect().bottom+1).map(c=>c.id)")
                    check(f'{lang}: curves stay inside their boxes', not cut, cut)
                check(
                    f'{lang}: window {m}',
                    ok,
                    (left[:5], 'out' if out else '', 'xov' if xov else '', f'title={ttl!r} prev={prev_title!r}'),
                )
                prev_title = ttl
                dead = await pg.evaluate(DEAD)
                if dead:
                    check(f'{lang}: window {m}: every button calls a function that exists', False, dead)
            # Assistant: opens, answers go to the right subject, the microphone stops when another window opens
            await pg.evaluate("openModal('ai_voice')")
            await pg.wait_for_timeout(200)
            left, out, xov, ttl = await pg.evaluate(LEFT)
            check(f'{lang}: assistant opens inside the window', not out and not xov and bool(ttl), (out, xov, ttl))
            if lang != 'ar':
                await pg.evaluate("ERT_AI_VOICE.runAdvisorForm()")
                await pg.wait_for_timeout(150)
                left += (await pg.evaluate(LEFT))[0] + await pg.evaluate("""(()=>{const o=[];for(const q of ['Current survey summary','Compare all arrays','equation','red electrodes','safety','usb','how do I export','font','Explain the Pole-Pole array','equatorial','zzqq']){const a=ERT_AI_VOICE.generateAnswer(q),d=document.createElement('div');d.innerHTML=L10N.html(a.html+a.acts.map(x=>'<p>'+x.lbl+'</p>').join(''));const m=/[\\u0600-\\u06ff][^\\n]*/.exec(d.textContent);if(m)o.push(q+': '+m[0].slice(0,60))}return o})()""")
                check(f'{lang}: the assistant has no Arabic', not left, left[:5])
            if lang in ASK:
                left = await pg.evaluate("l=>L10N.missing(l).length", lang)
                check(f'{lang}: every phrase is translated', left == 0, left)
                wrong = await pg.evaluate("L=>L.filter(([q,a])=>{const d=document.createElement('div');d.innerHTML=L10N.html(ERT_AI_VOICE.generateAnswer(q).html);return !d.textContent.includes(a)})", ASK[lang])
                check(f'{lang}: the assistant understands questions in its language', not wrong, wrong)
                # the program waits 120 ms when the browser is still speaking the plan before it, so wait for the words
                said = await pg.evaluate("(async()=>{const y=speechSynthesis,f=y.speak,o=[];y.speak=u=>o.push(u.text);ERT_AI_VOICE.ask('red electrodes',true);for(let i=0;i<40&&!o.length;i++)await new Promise(r=>setTimeout(r,50));y.speak=f;return o.join(' ')})()")
                check(f'{lang}: the voice gets words, no pictures or units as symbols', said and not any(ord(c) > 0xffff or 0xd800 <= ord(c) < 0xe000 or c == '\ufffd' for c in said) and 'k\u03a9' not in said and 'кОм' not in said, said)
                eng = await pg.evaluate("""(()=>{const l=document.documentElement.lang,box=document.createElement('div'),was=ERT_AI_VOICE.getVoiceCfg().profile,o=[];document.body.append(box);
                  const V=n=>({name:n,lang:({zh:'zh-CN',ja:'ja-JP',ko:'ko-KR',pt:'pt-BR'})[l]||l,voiceURI:n,localService:true}),f=speechSynthesis.getVoices,read=()=>{ERT_AI_VOICE.renderVoiceSettings(box,'');const w=document.createTreeWalker(box,4),r=[];let n;while(n=w.nextNode())if(/[A-Za-z]{2}/.test(n.data))r.push(n.data.trim());box.querySelectorAll('[title]').forEach(e=>r.push(e.title));r.push(box.querySelector('#aiVoiceTestTxt').defaultValue);return r};
                  for(const p of ['ios','android'])for(const v of [[],[V('Voice male')],[V('Voice female')],[V('X Online (Natural)')]]){speechSynthesis.getVoices=()=>v;ERT_AI_VOICE.setVoiceCfg({profile:p,gender:v[0]&&/ male/.test(v[0].name)?'female':'male'});const mine=read();
                    Object.defineProperty(document.documentElement,'lang',{value:'en',configurable:true});const en=new Set(read());delete document.documentElement.lang;o.push(...mine.filter(x=>en.has(x)||/[\u0600-\u06ff]/.test(x)))}
                  speechSynthesis.getVoices=f;ERT_AI_VOICE.setVoiceCfg({profile:was,gender:'auto'});box.remove();return [...new Set(o)]})()""")
                eng = [x for x in eng if x not in SAME.get(lang, []) + ['Google Speech Services']]
                check(f'{lang}: the voice settings page is only in its language', not eng, eng)
                gap = await pg.evaluate("['how do I export','red electrodes'].flatMap(q=>{const d=document.createElement('div');d.innerHTML=L10N.html(ERT_AI_VOICE.generateAnswer(q).html);return d.textContent.match(/\\S+\\s+[,，。、](?=\\s|$|[^\\x00-\\x7f])/g)||[]})")
                check(f'{lang}: no space before a comma in the answers', not gap, gap)
                if lang == 'ru':
                    pl = await pg.evaluate("[1,4,11,22,47,128].map(n=>L10N.tx(n+' قطب'))")
                    check('ru: number of electrodes takes the right ending', pl == ['1 электрод', '4 электрода', '11 электродов', '22 электрода', '47 электродов', '128 электродов'], pl)
                if lang == 'uk':
                    pl = await pg.evaluate("[1,4,11,22,47,128].map(n=>L10N.tx(n+' قطب'))")
                    check('uk: number of electrodes takes the right ending', pl == ['1 електрод', '4 електроди', '11 електродів', '22 електроди', '47 електродів', '128 електродів'], pl)
                if lang == 'pl':
                    pl = await pg.evaluate("[1,4,12,16,24,64,128].map(n=>L10N.tx(n+' قطب'))")
                    check('pl: number of electrodes takes the right ending', pl == ['1 elektroda', '4 elektrody', '12 elektrod', '16 elektrod', '24 elektrody', '64 elektrody', '128 elektrod'], pl)
                same = await pg.evaluate("L10N.tx('A')")
                check(f'{lang}: electrode letter A stays A', same == 'A', same)
                far = await pg.evaluate("(()=>{const r=ERT_AI_VOICE.computePlan({target:'void',depth:30,soil:'tight',count:16});return [r.plan.arr,[20,30].every(k=>r.html.includes(' = '+Math.round(r.plan.lineLen*k)+' م:'))&&/7\\.5%[^]*5%/.test(r.html)]})()")
                check(f'{lang}: Pole-Pole plan gives the distance and error of B and N at 20 and 30 times the longest spacing', far == ['pole_pole', True], far)
            if lang == 'ar':
                acts = await pg.evaluate("""(()=>{const f=new Set();for(const q of ['ملخص المسح الحالي','اشرح مصفوفة Pole-Dipole','قارن بين كل المصفوفات','معادلة RMS','حل الأقطاب الحمراء وارتفاع RMS','شرح نظام الأمان REV228','الميكروكنترولر','كيف أصدر إلى Surfer','إعدادات الخريطة','عاوز أبحث عن ذهب على عمق 15 متر'])
                  for(const red of [0,9]){S.electrodes[0].rc=red;for(const a of ERT_AI_VOICE.generateAnswer(q).acts)for(const m of a.fn.matchAll(/(?<![.\\w'])([A-Za-z_]\\w*)\\s*\\(/g))if(eval('typeof '+m[1])!=='function')f.add(m[1])}
                  const g=q=>ERT_AI_VOICE.generateAnswer(q).html;
                  return {dead:[...f],red:g('حل الأقطاب الحمراء وارتفاع RMS').includes('الصيانة'),fault:g('ما معنى FAULT_LATCHED').includes('FAULT_LATCHED'),scan:!g('before the scan').includes('الخطة العلمية'),sq:!g('مسح مربع').includes('Square Array')}})()""")
                check('assistant: buttons work and questions reach the right answer', not acts['dead'] and all(acts[k] for k in ('red', 'fault', 'scan', 'sq')), acts)
                mic = await pg.evaluate("""(async()=>{let on=0;const was=[window.SpeechRecognition,window.webkitSpeechRecognition];window.SpeechRecognition=class{start(){on++}abort(){on--}};ERT_AI_VOICE.toggleDictation();const a=on;openModal('manual');const b=on;[window.SpeechRecognition,window.webkitSpeechRecognition]=was;return [a,b]})()""")
                check('assistant: the microphone stops when another window opens', mic == [1, 0], mic)
                got = await pg.evaluate("""(()=>{const f=speechSynthesis.getVoices,V=n=>({name:n[0],lang:n[1],voiceURI:n[0],default:/David/.test(n[0])}),D=["Microsoft David - English (United States)","en-US"],H=["Microsoft Hoda - Arabic (Arabic )","ar-EG"],N=["Microsoft Naayf - Arabic (Saudi Arabia)","ar-SA"],l=document.documentElement.lang;document.documentElement.lang="ar";
                  const t=L=>{speechSynthesis.getVoices=()=>L.map(V);return (ERT_AI_VOICE.pickBestVoice({gender:"male",profile:"ios",iosQuality:"enhanced",voiceURI:D[0]}).voice||{}).name||""},o=[t([D]),t([D,H]),t([D,H,N])];speechSynthesis.getVoices=f;document.documentElement.lang=l;return o})()""")
                check(f'{lang}: Arabic is never read by an English voice, a man is chosen when there is one', got[0] == '' and 'Hoda' in got[1] and 'Naayf' in got[2], str(got))
                duck = await pg.evaluate("""(()=>{const f=speechSynthesis.getVoices,k=speechSynthesis.speak;speechSynthesis.getVoices=()=>[];speechSynthesis.speak=()=>{};const v=SND.getCfg(),kept=()=>Object.values(localStorage).filter(x=>/"vol"/.test(x)).map(x=>JSON.parse(x).vol)[0];SND.setCfg({vol:80,mute:false});const real=SND.duck,said=[];SND.duck=x=>{said.push(x);real(x)};S.settingsPage='ai_voice_cfg';openModal('settings');ERT_AI_VOICE.testVoice();const r=[said.some(x=>x<1),kept()];openModal('about');r.push(said.at(-1)===1&&SND.getCfg().vol===80);SND.duck=real;SND.setCfg({vol:v.vol,mute:v.mute});speechSynthesis.getVoices=f;speechSynthesis.speak=k;return r})()""")
                check('assistant: the lowered program sound is never saved and comes back', duck == [True, 80, True], duck)
            grow = await pg.evaluate("""(()=>{closeModal(true);const o=[],keep=localStorage.getItem("ert_os_dock_size_v1");for(const id of ["botTaskbarBody","lineToolsBody"]){dockResetSize(id);dockOpen(id,true);const e=dockEl(id),b=[...e.querySelectorAll(".btn")].at(-1),h=()=>parseFloat(getComputedStyle(b).fontSize)*(b.getBoundingClientRect().height/b.offsetHeight||1),W=e.offsetWidth,H=e.offsetHeight;const k=()=>+e.style.getPropertyValue("--dk")||1;const app=document.querySelector(".app");_saveDockSize(id,{l:8,w:app.offsetWidth-16,h:app.offsetHeight-90});dockApplySize(id);const big=k(),over=e.scrollHeight-e.clientHeight;dockResetSize(id);o.push([id,big,k(),over]);dockOpen(id,false)}if(keep)localStorage.setItem("ert_os_dock_size_v1",keep);return o})()""")
            check(f'{lang}: the content of a panel grows with the panel', all(g[1] > 1.02 and g[2] == 1 for g in grow) and grow[0][3] <= 1, str(grow))
            dev = await pg.evaluate("""(async()=>{const real=window.isFactoryPin,o=[],wait=n=>new Promise(r=>setTimeout(r,n)),put=async(on,sn,ok)=>{window.isFactoryPin=async()=>ok;openSettings('compat');compatSn.value=sn;compatPin.value='0000';await COMPAT.set(on);return COMPAT.on()+COMPAT.sn()},demo=async()=>{await MCU_HUB.testAutoInstallDemo('usb');await wait(150);return MCU_HUB.getState().live};
              o.push(await put(true,'ERT-0001',false),await put(true,'ERT-0001',true),await demo(),await put(false,'',false),await put(true,'sim-4000',true),await demo(),await put(false,'',true),await demo());await MCU_HUB.disconnect();window.isFactoryPin=real;closeModal(true);
              const a=DEVICE.sn(),id='ab12'.repeat(16),J='ERTINFO'+JSON.stringify({name:'Windows 11',mac:['Wi-Fi 12-34-56-AB-CD-EF'],lan:['192.168.1.5'],id}),r=[DEVICE.take(J),DEVICE.sn()];DEVICE.take(J);o.push(/^ERT4K(-[2-9A-Z]{4}){3}$/.test(a),r[0],DEVICE.sn()===r[1],!JSON.stringify(BACKUP_PARTS).includes('device'));return o})()""")
            check(f'{lang}: compatibility needs the factory password and accepts one microcontroller; the serial number of a Windows stays the same', dev == ['false', 'trueERT-0001', False, 'trueERT-0001', 'trueSIM-4000', True, 'false', True, True, True, True, True], str(dev))
            kept = await pg.evaluate("""(()=>{closeModal(true);const K=userKey('ert_os_saved_files_v1'),S1=userKey('ert_os_last_session_v1'),old=[localStorage.getItem(K),localStorage.getItem(S1)],real=Storage.prototype.setItem,realDl=window.dl,o=[],N=Array.from({length:30},(_,i)=>({name:'N'+i,date:'x'})),put=l=>real.call(localStorage,K,JSON.stringify(l)),work=()=>{rebuildSurvey(false);S.scanIdx=5;S.unsaved=true;saveLastSession(true)},names=()=>getSavedFiles().filter(f=>/^N\\d/.test(f.name)).length;
              work();put(N);resetSurveyScan();o.push(names(),getSavedFiles()[0].autoCopy===true);
              let files=[];window.dl=(n,t)=>files.push([n,JSON.parse(t).data.files.length]);work();put(N);Storage.prototype.setItem=function(k,v){if(k===K&&JSON.parse(v).length>30)throw new DOMException('q','QuotaExceededError');return real.call(this,k,v)};
              try{resetSurveyScan()}finally{Storage.prototype.setItem=real;window.dl=realDl}o.push(names(),files.length,files[0]&&/^ERT_Backup/.test(files[0][0])&&files[0][1]===1);
              old[0]===null?localStorage.removeItem(K):real.call(localStorage,K,old[0]);if(old[1])real.call(localStorage,S1,old[1]);rebuildSurvey(false);S.unsaved=false;return o})()""")
            check(f'{lang}: a named file is never removed by the program, and work that finds no space goes to a file', kept == [30, True, 30, 1, True], str(kept))
            toc = await pg.evaluate("""(()=>{const o=[],was=location.href;openModal('manual');for(const d of ERT_LIBRARY.docs){ERT_LIBRARY.select(d.id);const t=document.querySelector('.lib-toc'),v=t&&t.parentElement;if(!v){o.push(d.id+' no index');continue}const A=[...t.querySelectorAll('a')],n=(d.body().match(/^###? /gm)||[]).length;if(A.length!==n)o.push(d.id+' '+A.length+'/'+n);for(const a of A){const m=a.closest('details');if(m)m.open=true;a.click();const e=document.getElementById(a.getAttribute('href').slice(1)),y=e?e.getBoundingClientRect().top-v.getBoundingClientRect().top:-99;if(y<-8||(y>40&&v.scrollTop<v.scrollHeight-v.clientHeight-4))o.push(d.id+' '+a.textContent)}
              const b=[...v.querySelectorAll('.lib-back')].pop();b.click();if(Math.abs(t.getBoundingClientRect().top-v.getBoundingClientRect().top)>40&&v.scrollTop>4)o.push(d.id+' back')}
              const D=new DOMParser().parseFromString(ERT_LIBRARY.buildPrintableHtml(false),'text/html'),ids=[...D.querySelectorAll('[id]')].map(e=>e.id);if(new Set(ids).size!==ids.length)o.push('print: two equal ids');if([...D.querySelectorAll('.lib-toc a')].some(a=>!D.getElementById(a.getAttribute('href').slice(1))))o.push('print: dead title');if(D.querySelector('.lib-more:not([open])'))o.push('print: folded');if(location.href!==was)o.push('address');closeModal(true);return o})()""")
            check(f'{lang}: every book has its index, every title goes to its place and back', toc == [], str(toc[:6]))
            named = await pg.evaluate("Object.entries(ERT_LIBRARY.sci).filter(([k,n])=>!(ERT_AI_VOICE.generateAnswer(n).html||'').replace(/<svg[^]*?<\\/svg>/g,'').replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ').slice(0,90).includes(n)).map(v=>v[1])")
            check(f'{lang}: the assistant answers about the array that was named', named == [], str(named))
            draws = await pg.evaluate("Object.keys(ERT_LIBRARY.arrays).filter(k=>{const t=ERT_LIBRARY.withRoles(ERT_LIBRARY.arrays[k].svg)+ERT_LIBRARY.sensMap(k),ar=document.documentElement.lang==='ar';return ar?!/حقن [+]</.test(t):/[\\u0600-\\u06ff]/.test(t)||!/Injection [+]</.test(t)})")
            check(f'{lang}: the drawings of the library name the work of every electrode in the language of the book', draws == [], str(draws))
            lay = await pg.evaluate("""(async()=>{const o=[],was=[selArray.value,S.scanIdx],wait=n=>new Promise(r=>setTimeout(r,n)),ar=document.documentElement.lang==='ar',bad=(k,x)=>o.push(k+': '+x),P=document.getElementById('arrGuideBody');closeModal(true);
              for(const k of ARR_GUIDE.keys){selArray.value=k;rebuildSurvey(false);dockOpen('arrGuideBody',true);await wait(70);if(ARR_GUIDE.now().k!==k)bad(k,'does not open on the present array');if(!fvGInfo.textContent)bad(k,'no text');if(!ar&&/[\\u0600-\\u06ff]/.test(P.innerText))bad(k,'arabic');if(P.scrollWidth>P.clientWidth+1)bad(k,'too wide');
                if(k==='pole_pole'&&!/7\\.5%[^]*5%/.test(fvGInfo.textContent))bad(k,'error of the remote electrodes');const sig=q=>'ABMN'.split('').map((c,i)=>[q[i],c]).filter(v=>v[0]).sort((a,b)=>a[0]-b[0]).map(v=>v[1]).join('');
                {const box=fvGInfo.innerHTML,has=/class="mv ds"/.test(box),qs=arrayQuads(k,S.count),D=(q,x,y)=>Math.abs(q[x]-q[y]),F={schlum:[['m','n']],dipole:[['a','b'],['m','n']],gradient:[['m','n']],pole_dipole:[['m','n']]}[k]||[],E={wenner:['am','mn','nb'],wenner_beta:['ba','am','mn'],wenner_gamma:['am','mb','bn'],schlum:['am','nb']}[k];if(has!==!['reciprocal','full','matrix'].some(x=>k.includes(x)))bad(k,'distances shown: '+has);if(!has!==!/class="mv ds"/.test(ARR_GUIDE.distHtml(k)))bad(k,'distances');if(F.length&&!/class="fx ds"/.test(box))bad(k,'no fixed distance');if(qs.some(q=>F.some(f=>![1,2,4].includes(D(q,...f)))))bad(k,'fixed distance is not a, 2a or 4a');if(E&&qs.some(q=>new Set(E.map(e=>D(q,e[0],e[1]))).size>1))bad(k,'distances not equal');if(k==='gradient'){const L=S.count-1,w=[...new Set(qs.map(q=>D(q,'a','b')))].sort((x,y)=>x-y).join(),t=[...new Set([Math.min(L,12),Math.min(L,18),L])].join();if(w!==t)bad(k,'A-B '+w+' / '+t)}{const R=[...document.querySelectorAll('#arrGuideBody .ag-r')].map(e=>[...e.querySelectorAll('b')].map(b=>b.textContent).join('')),one=x=>{const q=arrayQuads(x,14).find(q=>q.tag!=='PDR'),e=['A','B','M','N'],v=[q.a,q.b,q.m,q.n].map((p,i)=>p||(i===1?-9:99));return e.map((c,i)=>[v[i],c]).sort((a,b)=>a[0]-b[0]).map(z=>z[1]).join('')},w=(k==='full_matrix'?['wenner','dipole','schlum','gradient']:[k]).map(x=>k==='pole_dipole'?one(x).replace(/N/,'')+'N':one(x));if(R.join()!==w.join())bad(k,'roles '+R+' / '+w)}}
                const st=ARR_GUIDE.steps(k),all=arrayQuads(k,14),key=q=>[q.a,q.b,q.m,q.n].join();if(st.length!==all.length||new Set(st.map(q=>q.join())).size!==st.length||all.some(q=>!st.some(p=>p.join()===key(q))))bad(k,'not the whole array '+st.length+' of '+all.length);if(k!=='full_matrix'){const ok=new Set(ARR_GUIDE.steps(k).map(sig)),q=S.readings.find(q=>k!=='reciprocal'&&!ok.has(sig([q.a,q.b,q.m,q.n])));if(q)bad(k,'order '+JSON.stringify([q.a,q.b,q.m,q.n]))}dockOpen('arrGuideBody',false)}
              dockOpen('arrGuideBody',true);ARR_GUIDE.pick('dipole');await wait(60);if(ARR_GUIDE.now().k!=='dipole'||S.arr==='dipole')bad('pick',S.arr);dockOpen('botTaskbarBody',true);dockOpen('arrGuideBody',true);if(ARR_GUIDE.now().k!==S.arr||fvGSel.value)bad('closing','does not go back');dockOpen('arrGuideBody',false);
              {const was=ARR_GUIDE.speed(),n=20,ms={xslow:4000,slow:2500,mid:1500,fast:800};dockOpen('arrGuideBody',true);await wait(60);for(const v of [...Object.keys(ms),'max']){fvGSpeed.value=v;fvGSpeed.dispatchEvent(new Event('change'));if(ARR_GUIDE.speed()!==v||localStorage.getItem('ert_os_guide_speed_v1')!==v)bad('speed',v);if(ms[v]&&(ARR_GUIDE.clock(n,ms[v]*12.5)[0]!==12||ARR_GUIDE.clock(n,ms[v]*3.5)[0]!==3))bad('speed','steps '+v)}if(!ar&&/[\\u0600-\\u06ff]/.test(fvGSpeed.closest('label').textContent))bad('speed','Arabic');ARR_GUIDE.setSpeed(was);dockOpen('arrGuideBody',false)}
              openSettings('arrays');await wait(120);{const m=document.querySelectorAll('#modalBody .ag-menu-card').length;if(m!==ARR_GUIDE.keys.length)bad('page',m)}for(const k of ARR_GUIDE.keys){ARR_GUIDE.openPage(k);await wait(60);const c=[...document.querySelectorAll('canvas[data-ag]')];if(c.length!==1||c[0].dataset.ag!==k){bad('page',k+' does not open');continue}if(k===ARR_GUIDE.keys[0]){const u=c[0].toDataURL();await wait(1500);if(c[0].toDataURL()===u)bad('page','does not move')}}closeModal(true);
              if(!(ERT_AI_VOICE.generateAnswer('Pole-Pole').html||'').includes('7.5%'))bad('assistant','7.5%');selArray.value=was[0];rebuildSurvey(false);S.scanIdx=Math.min(was[1],S.readings.length);return o})()""")
            check(f'{lang}: layout of every array: opens on the present one, moves, in the order the program measures', lay == [], str(lay))
            keys = await pg.evaluate("""(()=>{const ev=k=>document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true,cancelable:true})),vals=()=>[...document.querySelectorAll('select,input[type=number],input[type=range]')].map(e=>e.value).join(),o={};
              for(const k of ['home','tools','ctl','lang','sound','W:safe']){openSettings(k);const L=KEYS.layer(),A=KEYS.list(L),v=vals(),seen=new Set(),q=[];document.activeElement.blur();ev('ArrowDown');q.push(document.activeElement);seen.add(document.activeElement);while(q.length){const e=q.shift();for(const d of ['ArrowDown','ArrowUp','ArrowLeft','ArrowRight']){e.focus({preventScroll:true});ev(d);const n=document.activeElement;if(!seen.has(n)){seen.add(n);q.push(n)}}}const miss=A.filter(e=>!seen.has(e)).length;if(miss||v!==vals())o[k]=[miss,v===vals()]}
              openSettings('home');openSettings('tools');ev('Escape');o.back=S.settingsPage;ev('Escape');o.open=S.openModalId;return o})()""")
            check(f'{lang}: arrows reach every control and change nothing, Esc goes back', keys == {'back': 'home', 'open': None}, str(keys))
            helpless = await pg.evaluate("""(()=>{const o=new Set(),see=()=>document.querySelectorAll('button,a[href],input:not([type=hidden]),select,textarea,summary').forEach(e=>{const r=e.getBoundingClientRect();if(r.width<4||r.height<4||e.matches('.lang-opt'))return;const t=HELP.textOf({e});if(!HELP.keyOf(e)||!t||!t[1])o.add((e.id||e.innerText||e.type).slice(0,30)+' '+(e.getAttribute('onclick')||'').slice(0,40))});closeModal(true);see();for(const d of ['botTaskbarBody','lineToolsBody']){dockOpen(d,true);see();dockOpen(d,false)}for(const p of SET_NAV.map(x=>x[0])){openSettings(p);see()}for(const m of ['files','ai_report','tbl','elecs','rc','tomo','csv_read','saved_pins','save_pin','update','mcu','ai_voice','manual','g_account','grid','save_name']){closeModal(true);openModal(m);see()}closeModal(true);return [...o]})()""")
            check(f'{lang}: every button and field has its help text (manuals/help-bubbles.js)', not helpless, str(helpless[:12]))
            first = await pg.evaluate("""(()=>{const k=c=>{const b=document.createElement('button');b.setAttribute('onclick',c);return HELP.keyOf(b)};return [k("faultLatch();openModal('safe');"),k("snapStartToGps();openModal('grid')"),k("precacheAreaTiles();toggleGMapLayersSheet(false)"),k("closeModal(true);renderAiTargetPinsOnMap(1);"),k("gridSet('view','cut')")]})()""")
            check(f'{lang}: a button with two actions is explained by what it does first', first == ['faultLatch(', 'snapStartToGps(', 'precacheAreaTiles(', 'renderAiTargetPinsOnMap(', "gridSet('view','cut')"], str(first))
            bub = await pg.evaluate("""(async()=>{const was=HELP.cfg(),w=t=>new Promise(r=>setTimeout(r,t)),b=()=>document.getElementById('helpBubble')?.classList.contains('show')||false,e=document.getElementById('btnRunBelow'),ov=x=>x.dispatchEvent(new PointerEvent('pointerover',{bubbles:true,pointerType:'mouse',clientX:300,clientY:300}));HELP.set({on:true,delay:.4,areas:true,stay:0});ov(e);await w(150);const a=b();await w(450);const c=b(),r=c&&document.getElementById('helpBubble').getBoundingClientRect();ov(document.body);await w(60);const d=b();HELP.set({on:false});ov(e);await w(550);const f=b();HELP.set(was);ov(document.body);return [a,c,d,f,!!r&&r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight]})()""")
            check(f'{lang}: the help bubble waits, shows inside the screen, leaves, and can be turned off', bub == [False, True, False, False, True], str(bub))
            own = await pg.evaluate("""((l)=>{const H=ERT_HELP,o=[],W=/\\b(the|and|with)\\b/i;if(!H[l])return null;const T=H[l]||{},A=H[l+'Areas']||{},num=t=>(t.match(/\\d+(\\.\\d+)?/g)||[]).sort().join();
              for(const k in H.keys){const t=T[k];if(!t||t===H.keys[k][1]||/[\\u0600-\\u06ff]/.test(t)||W.test(t)||num(t)!==num(H.keys[k][1]))o.push(k)}for(const k in H.areas){const t=A[k];if(!t||!t[0]||!t[1]||W.test(t.join(' ')))o.push(k)}for(const k of [...Object.keys(T),...Object.keys(A)])if(!H.keys[k]&&!H.areas[k])o.push('unknown '+k);
              const e=document.getElementById('btnTaskbarBelow'),a=document.getElementById('secStats');if(HELP.textOf({e})[1]!==T['#btnTaskbarBelow'])o.push('button shows another language');if(HELP.textOf({e:a,area:'#secStats'})!==A['#secStats'])o.push('area shows another language');return o})""" + f"('{lang}')")
            if own is not None: # languages without a table in help-bubbles.js show English
                check(f'{lang}: the help bubbles speak this language, with the same numbers', not own, str(own[:12]))
            # Verify the action buttons of the power modal
            await pg.evaluate("openModal('power')")
            await pg.wait_for_timeout(120)
            pwr = await pg.evaluate("[...document.querySelectorAll('#modalBody button')].map(b=>(b.getAttribute('onclick')||'').match(/winPowerAction\\('(\\w+)'/)?.[1]).filter(Boolean).sort()")
            check(f'{lang}: the power window has each of its seven actions once', pwr == ['exit_kiosk', 'lock', 'restart', 'restart_pc', 'shutdown', 'sleep', 'update'], str(pwr))
            check(f'{lang}: no page errors', not pg.er, pg.er)
            await pg.context.close()

        # 2b. Settings are a window of their own: nothing pressed in them may lead out, and every page has a way back
        pg = await new_page(1366, 768, 'ar'); lost = []
        for k in ('home', 'ctl', 'tools', 'lang', 'maps', 'screen', 'sound', 'help', 'ai_voice_cfg', 'time', 'lock', 'google', 'offline', 'W:safe', 'W:saved_pins'):
            go = f"closeModal(true);openSettings('{k}')" if k[:2] != 'W:' or k == 'W:safe' else f"closeModal(true);openSettings('tools');openModal('{k[2:]}')"
            await pg.evaluate(go); n = await pg.evaluate("document.querySelectorAll('#modalBody button').length")
            for i in range(n):
                await pg.evaluate(go)
                hit = await pg.evaluate("""i=>{const e=document.querySelectorAll('#modalBody button')[i],f=e&&e.getAttribute('onclick')||'';if(!e||e.disabled||/startPick|lockDeviceNow|flyTo|forceHard|signIn|confirm|reload/.test(f))return '';e.click();return f||e.innerText}""", i)
                await pg.wait_for_timeout(25)
                if hit and not await pg.evaluate(f"document.getElementById('modalBg').classList.contains('open')&&S._inSet&&({str(k == 'home').lower()}||document.getElementById('modalBackSettingsBtn').offsetParent!==null)"): lost.append((k, hit[:60]))
        check('settings: no button leads out', not lost, lost)
        await pg.evaluate("closeModal(true);openSettings('time');saveAppSettings()"); check('settings: saving stays on the page', await pg.evaluate("S.openModalId==='settings'&&S.settingsPage==='time'"))
        await pg.evaluate("openSettings('tools');openModal('saved_pins');openModal('save_pin');savePinFromModal()"); check('settings: a saved place returns to the list of places', await pg.evaluate("S.openModalId") == 'saved_pins')
        await pg.evaluate("settingsBack()"); one = await pg.evaluate("S.openModalId+S.settingsPage"); await pg.evaluate("settingsBack()"); two = await pg.evaluate("S.openModalId+S.settingsPage"); check('settings: back goes step by step to the first page', (one, two) == ('settingstools', 'settingshome'), (one, two))
        await pg.evaluate("modalBg.click()"); stay = await pg.evaluate("S.openModalId"); await pg.click('.modal-h [data-i18n=closeBtn]'); check('settings: only the close button leaves', stay == 'settings' and await pg.evaluate("S.openModalId") is None)
        await pg.evaluate("openModal('files');closeModal()"); check('a window opened outside the settings closes as before', await pg.evaluate("!S.openModalId&&!modalBg.classList.contains('open')")); await pg.context.close()

        # Owner's rule (2026-12-27): the area can be marked with three points on the map, by a button at the top of the square window
        pt = await b.new_page(viewport={'width': 1366, 'height': 768})
        await pt.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        await pt.goto(APP); await pt.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        await pt.evaluate("enterApp('new_gps');HELP.set({on:false})"); await pt.wait_for_timeout(800)
        three = await pt.evaluate("(()=>{const n=()=>[...document.querySelectorAll('button')].filter(x=>x.getAttribute('onclick')==='gridPick()'&&x.offsetParent&&!x.disabled).length;openModal('grid');const a=n();gridConfig('on',true);return [a,n(),MAP_WEBGL_UNAVAILABLE]})()")
        size = None
        if not three[2]:
            await pt.locator('button[onclick="gridPick()"]:visible').first.click(); await pt.wait_for_timeout(1500)
            box = await pt.evaluate("(()=>{const r=document.getElementById('map').getBoundingClientRect();return [r.left,r.top,r.width,r.height]})()")
            for fx, fy in ((.35, .4), (.6, .4), (.6, .75)):
                await pt.mouse.click(box[0] + box[2]*fx, box[1] + box[3]*fy); await pt.wait_for_timeout(500)
            size = await pt.evaluate("[S.pickMode,S.grid.on,S.openModalId,gridLen(),gridWid(),S.grid.n]")
        check('square: three points on the map set the area, its button is always there', three[:2] == [1, 1] and (size is None or (size[0] is None and size[1] and size[2] == 'grid' and 20 < size[3] < 80 and 5 < size[4] < 40 and size[5] >= 2)), (three, size))
        await pt.close()

        # 3. Item 4 — Square survey line-by-line, squarePlanDrag, save/dedup, rename, restore after reload
        pg = await new_page(1366, 768, 'ar')
        await pg.evaluate("gridConfig('on', true)")
        await pg.wait_for_timeout(200)
        sq_info = await pg.evaluate("""(()=>{
          const c = document.getElementById('sqPlan');
          const r = squarePlan(c, .72);
          return { on: S.grid.on, n: S.grid.n, w: c?.width || 0, h: c?.height || 0, k: r?.k || 0, len: gridLen(), wid: gridWid(), x: r?.x || 0, y: r?.y || 0, x0: r?.x0 || 0, y0: r?.y0 || 0 };
        })()""")
        check('square: gridConfig(on,true) & #sqPlan renders', sq_info['on'] and sq_info['w'] > 0 and sq_info['h'] > 0 and sq_info['k'] > 0, sq_info)
        # Drag yellow corner handle on #sqPlan to small size -> verify integer whole-metre clamp (B6)
        drag_res = await pg.evaluate("""(()=>{
          const c = document.getElementById('sqPlan');
          const cr = c.getBoundingClientRect(), z = SCR.zoomOf(c);
          const r = squarePlan(c, .72);
          const sx = cr.left + r.x * z, sy = cr.top + r.y * z;
          const ex = cr.left + (r.x0 + 10) * z, ey = cr.top + (r.y0 + 10) * z;
          c.dispatchEvent(new PointerEvent('pointerdown', { clientX: sx, clientY: sy, pointerId: 1, bubbles: true }));
          c.dispatchEvent(new PointerEvent('pointermove', { clientX: ex, clientY: ey, pointerId: 1, bubbles: true }));
          c.dispatchEvent(new PointerEvent('pointerup', { clientX: ex, clientY: ey, pointerId: 1, bubbles: true }));
          return { len: gridLen(), wid: gridWid() };
        })()""")
        check(
            'square: squarePlanDrag clamps to positive whole metres (B6)',
            drag_res['len'] >= 1 and drag_res['wid'] >= 1 and abs(drag_res['wid'] - round(drag_res['wid'])) < 1e-6 and abs(drag_res['len'] - round(drag_res['len'])) < 0.15,
            drag_res,
        )
        # A line stopped half way: its own button and the buttons of other lines must not lose its readings
        half = await pg.evaluate("""(()=>{const o=[],B=i=>document.querySelector(`#modalBody button[onclick="gridPickLine(${i})"]`),st=()=>[S.grid.cur,S.scanIdx,getLastSession().scanIdx];
          S.scanning=false;S.scanIdx=5;openModal('grid');for(const i of [0,1]){B(i).click();saveLastSession();saveLastSession();o.push(st())}
          const why=document.getElementById('guardNote').textContent;gridRedoLine();B(1).click();o.push(st());B(0).click();return [o,why]})()""")
        check('square: a line stopped half way keeps its readings', half[0] == [[0, 5, 5], [0, 5, 5], [1, 0, 0]] and '🔒' in half[1], half)
        # Scan line 1 & save, then scan line 2 & save
        await pg.evaluate("closeModal();S.simSpeed=999;S.checking=false;startSurveyScan()")
        await pg.wait_for_timeout(900)
        await pg.evaluate("gridSaveLine()")
        await pg.wait_for_timeout(200)
        await pg.evaluate("S.simSpeed=999;S.checking=false;startSurveyScan()")
        await pg.wait_for_timeout(900)
        await pg.evaluate("gridSaveLine()")
        await pg.wait_for_timeout(200)
        done_lines = await pg.evaluate("gridDone()")
        check('square: line-by-line scan & save progresses (>=2 lines)', done_lines >= 2, f'done={done_lines}')
        # Save whole square twice rapidly with same base name -> verify (2) deduplication (finalSaveName & saveCurrentSurvey)
        await pg.evaluate("quickSaveNow(finalSaveName('SquareSmoke', true)); quickSaveNow(finalSaveName('SquareSmoke', true));")
        names_after_save = await pg.evaluate("getSavedFiles().map(f => f.name)")
        check(
            'save: rapid duplicate timestamped names deduplicated with (2)',
            len(names_after_save) >= 2 and names_after_save[0] != names_after_save[1] and '(2)' in names_after_save[0],
            names_after_save[:3],
        )
        # Rename saved survey & verify persistence
        await pg.evaluate("openModal('files')")
        await pg.wait_for_timeout(150)
        renamed = await pg.evaluate("""(()=>{
          const btn = document.querySelector('#modalBody button[onclick*="renameSavedSurvey(0"]');
          if(!btn) return { ok:false, why:'no rename btn' };
          const box = btn.parentElement;
          renameSavedSurvey(0, btn);
          const inp = box.querySelector('input[type="text"]');
          const okBtn = box.querySelector('button.btn-green');
          if(!inp || !okBtn) return { ok:false, why:'no rename input' };
          inp.value = 'Renamed Square Alpha';
          okBtn.click();
          const list = getSavedFiles();
          return { ok: list[0]?.name === 'Renamed Square Alpha', first: list[0]?.name };
        })()""")
        check('rename: renameSavedSurvey persists new name', renamed.get('ok'), renamed)
        # Full backup: the places of the offline maps come back once, without claiming that their pictures are there
        area = await pg.evaluate("""(async()=>{const k=userKey('ert_os_offline_areas_v1'),old=localStorage.getItem(k),f=[],D=dl,g=()=>getOfflineMapAreas().map(a=>[a.id,a.tiles]);
          localStorage.setItem(k,JSON.stringify([{id:'off_1',name:'A',lat:30,lon:31,layer:'y',tiles:68,mb:1.6},{id:"x');alert(1",name:'B',lat:30,lon:31}]));
          dl=(n,t)=>f.push(t);exportFullBackup();dl=D;localStorage.removeItem(k);const o=[],inp=()=>({files:[new File([f[0]],'b.json')],value:''});
          await importFullBackup(inp());o.push(g(),document.getElementById('guardNote').textContent);await importFullBackup(inp());o.push(g());
          old===null?localStorage.removeItem(k):localStorage.setItem(k,old);closeModal(true);return o})()""")
        check('backup: offline map areas restored once', area[0] == [['off_1', 0]] == area[2] and '1 منطقة خرائط' in area[1], area)
        # Sections of the square: a saved point is a full circle only on its own section; the slices of the block cut the cell of the point
        pts = await pg.evaluate("""(async()=>{const g=S.grid,K={...g},P=CanvasRenderingContext2D.prototype,F=P.fillText,o=[],T=[];Object.assign(g,{on:true,lines:Array.from({length:g.n},()=>S.readings),vol:null,pts:[],view:'slices'});openModal('grid');gridSet('view','slices');
          const V=gridVolume(),wait=()=>new Promise(r=>setTimeout(r,120));g.pts=[{x:.5,y:.5,z:.9}];P.fillText=function(t,...a){if(this.canvas.id==='gridSec'&&/^P1/.test(t))T.push(t);return F.call(this,t,...a)};
          for(const z of [.2,.9,1]){gridSetPt({x:.5,y:.5,z});await wait();T.length=0;drawGridSections();o.push([...T],parseFloat(document.getElementById('gZ').textContent)===+document.getElementById('gpZ').value)}P.fillText=F;const z9='P1 Z='+(.9*V.D).toFixed(1);
          const at=V.at,C=document.createElement('canvas');C.width=C.height=300;
          const ks=z=>{const c=new Map();V.at=(i,j,k)=>{c.set(k,(c.get(k)||0)+1);return at(i,j,k)};drawGrid3D(C.getContext('2d'),300,300,{...g,view:'slices',cx:.5,cy:.5,cz:z,pts:[],pt:null});return [...c].sort((a,b)=>b[1]-a[1])[0][0]};
          const cut=[.2,.4,.66,.9,1].every(z=>ks(z)===Math.min(V.nz-1,Math.floor(z*V.nz)));V.at=at;Object.assign(g,K,{vol:null});closeModal(true);return [o,z9,cut]})()""")
        check('square sections: a point outside the section says where it is', pts[0][0] == [pts[1], 'P1', 'P1'] and pts[0][2] == ['P1', 'P1', 'P1'], pts)
        check('square sections: depth of the slice and of the point agree', pts[0][1] and pts[0][3] and pts[0][5] and pts[2], pts)
        # A reading that the user switched off is out of every number of the report, also of the tables by depth and by kind of ground
        off = await pg.evaluate("""(()=>{const R=S.readings,i=S.scanIdx,A=R.map(d=>d.active),r=R[0].rho,o=[];R.forEach((d,n)=>d.active=n===1);S.scanIdx=2;R[0].rho=R[1].rho+5000;
          const say=()=>{const a=runAiInterpretation(),L=repDepthLevels(),d=document.createElement('div');d.innerHTML=buildAiReportHtml(getClientMeta(),a);o.push([L.reduce((s,l)=>s+l.n,0),a.maxRho>=Math.max(...L.map(l=>l.max))-1,[...d.querySelectorAll('.ai-kpi')].find(e=>e.textContent.includes('إجمالي القراءات الفعالة')).querySelector('.val').textContent,/NaN|Infinity|undefined/.test(d.textContent)])};
          say();R.forEach(d=>d.active=false);say();R[0].rho=r;R.forEach((d,n)=>d.active=A[n]);S.scanIdx=i;return o})()""")
        check('report: a reading switched off is in none of its tables', off == [[1, True, '1', False], [0, True, '0', False]], off)
        # Success is said only after it happened: clearing the map store needs an answer, going to a saved area needs the map
        said = await pg.evaluate("""(async()=>{const o=[],al=alert,sw=swMessage,M=MAP_WEBGL_UNAVAILABLE,k=userKey('ert_os_offline_areas_v1'),old=localStorage.getItem(k),dis=S.mapDisabled;window.alert=t=>o.push(t.includes('⚠️')?'warn':'ok');
          for(const a of [null,{ok:true}]){swMessage=async()=>a;await clearOfflineTiles()}swMessage=sw;window.alert=al;
          localStorage.setItem(k,JSON.stringify([{id:'q',name:'ZZ',lat:30,lon:31}]));const go=()=>{setStatus('-');flyToOfflineArea('q');o.push([statusBanner.textContent.includes('ZZ'),MAP_OFF])};
          if(!MAP_OFF)toggleMapEnabled();MAP_WEBGL_UNAVAILABLE=true;go();MAP_WEBGL_UNAVAILABLE=M;go();
          if(!!S.mapDisabled!==!!dis)toggleMapEnabled();old===null?localStorage.removeItem(k):localStorage.setItem(k,old);return o})()""")
        check('offline maps: no success message when nothing was cleared or shown', said == ['warn', 'ok', [False, True], [True, False]], said)
        # Restore after closing / page reload
        await pg.evaluate("saveLastSession()")
        await pg.reload()
        await pg.wait_for_function(
            "getComputedStyle(document.getElementById('splashActions')).display!='none'",
            timeout=30000,
        )
        await pg.evaluate("enterApp('resume')")
        await pg.wait_for_timeout(500)
        restored = await pg.evaluate("({ gridOn: S.grid.on, done: gridDone(), savedCount: getSavedFiles().length, firstSaved: getSavedFiles()[0]?.name || '' })")
        check(
            'restore: session & saved files survive reload',
            restored['gridOn'] and restored['done'] >= 2 and restored['savedCount'] >= 2 and restored['firstSaved'] == 'Renamed Square Alpha',
            restored,
        )
        check('square/save/rename/restore: no page errors', not pg.er, pg.er)
        q = "[S.preset,S.arr,S.scen,S.count,S.spacingVal,S.targetDepthM,S.tonMs,curLayerKey,S.mapOpacity,S.ugStyle,S.miniFrac].join()"
        cx = await b.new_context(viewport={'width': 1366, 'height': 768}); kp = await cx.new_page()
        await kp.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:', 'blob:')) else r.abort())
        await kp.goto(APP); await kp.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=40000)
        await kp.evaluate("enterApp('new_gps')"); await kp.wait_for_timeout(700)
        await kp.evaluate("""(()=>{applySplashPreset('water',null,true);const s=(i,v)=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};s('selCount','32');s('selArray','dipole');s('inpSpacing','6.5');s('inpTon','500');setGoogleLayer('s');setMapOpacity(60);setUndergroundStyle('2d');setMiniHeightPct(55)})()""")
        want = await kp.evaluate(q); await kp.evaluate("openSettings('lang');saveAppSettings();closeModal(true)"); got = [await kp.evaluate(q)]
        for how in ('resume', 'new_gps'):
            await kp.reload(); await kp.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=40000)
            await kp.evaluate(f"enterApp('{how}')"); await kp.wait_for_timeout(900); got.append(await kp.evaluate(q))
        check('settings of the last use come back after closing (saving a page, resume, new survey)', all(x == want for x in got), str([want] + got))
        await kp.evaluate("toggleMapEnabled()"); await kp.reload(); await kp.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=40000)
        await kp.keyboard.press('ArrowDown'); op = await kp.evaluate("[document.getElementById('spBtnMapToggle').textContent, document.activeElement.id]")
        check('opening page: a closed map is shown closed, the first arrow stands on Continue', 'مغلقة' in op[0] and op[1] == 'spBtnResume', str(op)); await cx.close()
        await pg.context.close()

        # 4. Item 4 — Export bundle (8 files, SIM_MARK, B1 client meta guard, B2, B3 XSS/KML escaping, B4 EN HTML)
        pg = await new_page(1366, 768, 'ar')
        await pg.evaluate("S.simSpeed=999;S.checking=false;startSurveyScan()")
        await pg.wait_for_timeout(900)
        await pg.evaluate("""(()=>{
          openModal('ai_report');
          document.getElementById('repClientName').value = 'Alpha & <script>x</script> Co';
          document.getElementById('repSiteName').value = 'Site <A&B>';
          document.getElementById('repNotes').value = 'Note <b>ok</b>';
          saveClientMeta();
          closeModal();
          openModal('files');
        })()""")
        pkg_ar = await pg.evaluate("""(()=>{
          const pkg = buildAllFormatsPackage();
          const cm = getClientMeta();
          const byIdx = Object.fromEntries(pkg.files.map(f => [f.name.slice(0,2), f.data]));
          return {
            count: pkg.files.length,
            clientKept: cm.clientName.includes('Alpha') && !cm.clientName.includes('<script>'),
            notesClean: !cm.notes.includes('<b>'),
            hasSimHtml: byIdx['01'].includes('محاكاة') && byIdx['01'].includes('ليست نتائج ميدانية'),
            hasSimRes2: byIdx['02'].includes('SIMULATION'),
            hasSimRes3: !('03' in byIdx), // one line: no 3D file
            hasSimSurf: byIdx['04'].includes('SIMULATION'),
            hasSimKml: byIdx['05'].includes('SIMULATION') && byIdx['05'].includes('&amp;') && !byIdx['05'].includes('<script>'),
            hasSimTxt: byIdx['06'].includes('SIMULATION'),
            hasSimCsv: byIdx['07'].includes('SIMULATION'),
            hasSimJson: byIdx['08'].includes('SIMULATION'),
            hasExportFn: typeof exportClientHtmlReport === 'function',
          };
        })()""")
        check('export bundle: 7 files for one line + SIM_MARK + B1/B2/B3 checks', all([
            pkg_ar['count'] == 7, pkg_ar['clientKept'], pkg_ar['notesClean'],
            pkg_ar['hasSimHtml'], pkg_ar['hasSimRes2'], pkg_ar['hasSimRes3'],
            pkg_ar['hasSimSurf'], pkg_ar['hasSimKml'], pkg_ar['hasSimTxt'],
            pkg_ar['hasSimCsv'], pkg_ar['hasSimJson'], pkg_ar['hasExportFn'],
        ]), pkg_ar)
        # Switch to EN and confirm 01_Report_*.html inside ZIP is translated to English (B4)
        await pg.evaluate("setLanguage('en')")
        await pg.wait_for_timeout(200)
        en_rep_ok = await pg.evaluate("""(()=>{
          const pkg = buildAllFormatsPackage();
          const h = pkg.files[0].data;
          return h.includes('lang="en"') && h.includes('Integrated Geophysical Engineering Report') && !h.includes('التقرير الجيوفيزيائي الهندسي المتكامل');
        })()""")
        check('export bundle: EN mode translates 01_Report HTML (B4)', en_rep_ok)
        await pg.context.close()

        # 5. Item 4 — Microcontroller READ_ONLY allowlist, isLive(), failed connect lifecycle (B7), B8, B9, safe reset
        pg = await new_page(1366, 768, 'ar')
        await pg.evaluate("openModal('mcu')")
        await pg.wait_for_timeout(150)
        await pg.evaluate("openModal('about')")
        check('about: owner and rights are shown', await pg.evaluate("(document.getElementById('ownerCard')||{textContent:''}).textContent.includes('Eng. Shawky Elsharkawy')"))
        await pg.evaluate("openModal('mcu')")
        check('mcu: the button and its window are called «الاتصالات»', await pg.evaluate("document.getElementById('btnMcuTop').textContent.includes('الاتصالات') && document.getElementById('modalTitle').textContent.includes('الاتصالات')"))
        mcu_wide = await pg.evaluate("document.querySelector('.modal').classList.contains('wide')")
        await pg.evaluate("MCU_HUB.startSearch('usb')")
        await pg.wait_for_timeout(900)
        mcu_res = await pg.evaluate("""(async ()=>{
          const beforeSent = window.sent.length;
          await MCU_HUB.sendSafeCommand('INJECT 450');
          await MCU_HUB.sendSafeCommand('RELAY ON');
          await MCU_HUB.sendSafeCommand('HV_ON');
          const afterBlocked = window.sent.length;
          const st = MCU_HUB.getState();
          const blockLogs = st.logs.filter(l => l.includes('BLOCK')).length;
          await MCU_HUB.disconnect();
          const instBefore = (JSON.parse(localStorage.getItem('ert_os_mcu_installed_v1') || '[]')).length;
          MCU_HUB.updateCfg('wifiHost', '127.0.0.1');
          MCU_HUB.updateCfg('wifiPort', 1);
          await MCU_HUB.startSearch('wifi');
          const instAfter = (JSON.parse(localStorage.getItem('ert_os_mcu_installed_v1') || '[]')).length;
          return { beforeSent, afterBlocked, live: st.live, blockLogs, instBefore, instAfter };
        })()""")
        check(
            'mcu: .modal.wide + READ_ONLY blocks HV/relay + isLive=false without RX + failed connect not persisted',
            mcu_wide and mcu_res['afterBlocked'] == mcu_res['beforeSent'] and mcu_res['blockLogs'] >= 3 and (not mcu_res['live']) and mcu_res['instAfter'] == mcu_res['instBefore'],
            (mcu_wide, mcu_res),
        )
        # B8: startPickBendZone invokes mapNeed() when map is off (auto-enables map when WebGL is available)
        b8_ok = await pg.evaluate("(()=>{ if(!MAP_OFF) toggleMapEnabled(); S.pickMode=null; startPickBendZone(); return !MAP_OFF && S.pickMode === 'bend1'; })()")
        check('map guard: startPickBendZone calls mapNeed() when map is off (B8)', b8_ok)
        # B9: openModal('rc') closes cleanly without error and renders crisply at 125% zoom
        await pg.evaluate("SCR.set({ui:'125'}); openModal('rc'); closeModal(); openModal('rc');")
        await pg.wait_for_timeout(150)
        rc_ok = await pg.evaluate("(()=>{ const c=document.getElementById('rcModC'); return !!c && c.width > 0 && c.height > 0; })()")
        check('rc modal: null-safe early close + prepCanvas sizing at 125% zoom (B9)', rc_ok and not pg.er, pg.er)
        # Safe modal: FAULT_LATCHED never auto-clears; manual 3-step PIN 4000 clears & resets rstC/rstA
        safe_ok = await pg.evaluate("""(()=>{
          S.fsm = 'FAULT_LATCHED'; S.rstC = false; S.rstA = false;
          openModal('safe');
          const btns = [...document.querySelectorAll('#modalBody .grid3 button')];
          if(btns.length !== 3) return false;
          btns[0].click();
          const st1 = S.fsm === 'FAULT_LATCHED' && S.rstC === true && S.rstA === false;
          btns[1].click();
          const st2 = S.fsm === 'FAULT_LATCHED' && S.rstA === true;
          btns[2].click(); const st3 = S.fsm === 'FAULT_LATCHED';
          faultPin.value = '1234'; btns[2].click(); const st4 = S.fsm === 'FAULT_LATCHED';
          faultPin.value = '4000'; btns[2].click();
          const st5 = S.fsm === 'READY', set = (o, n, k) => { pinOld.value = o; pinNew.value = n; pinNew2.value = k; pinChange(); return faultPinNow(); };
          const pin = [set('1111','2580','2580'), set('4000','25','25'), set('4000','2580','2581'), set('4000','2580','2580'), set('2580','4000','4000')].join(); localStorage.removeItem('ert_os_fault_pin_v1');
          return st1 && st2 && st3 && st4 && st5 && pin === '4000,4000,4000,2580,4000' && S.fsm === 'READY' && S.rstC === false && S.rstA === false;
        })()""")
        check('safety: FAULT_LATCHED manual 3-step reset needs the right PIN (which can be changed) & clears rstC/rstA', safe_ok)
        await pg.evaluate("localStorage.setItem('ert_os_lock_v1',JSON.stringify({lockEnabled:true,users:[{user:'Ali',pass:'secret',role:'مدير'}]}));lockDeviceNow();loginUser.value='Ali';loginPass.value='1111';unlockDevice()")
        await pg.wait_for_function("loginErr.style.display==='block'", timeout=20000)
        shut = await pg.evaluate("splashActions.style.display==='none'&&!S.currentUser"); await pg.evaluate("loginPass.value='secret';unlockDevice()")
        check('login: a wrong password is refused, the right one opens', shut and await pg.evaluate("splashActions.style.display==='flex'&&S.currentUser.user==='Ali'"))
        check('mcu/guards/safety: no page errors', not pg.er, pg.er)
        await pg.context.close()

        # 6. Item 5 — 1280x720 at 125% and 150% UI size (AR, EN, DE, TR & RU, Map On + Map Off)
        for lang in ('ar', 'en', 'de', 'tr', 'ru', 'zh', 'ja', 'ko', 'pt', 'it', 'nl', 'pl', 'id', 'uk', 'vi', 'el'):
            pg = await new_page(1280, 720, lang)
            over = await pg.evaluate("(()=>{const n=document.querySelector('.brand-txt b').getBoundingClientRect();return [...document.querySelectorAll('#topHdr button')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.left<n.right-1&&r.right>n.left+1&&r.top<n.bottom&&r.bottom>n.top}).map(e=>e.textContent.trim())})()")
            check(f'1280x720 {lang}: no button covers the product name', not over, over)
            for ui_val in ('125', '150'):
                await pg.evaluate(f"if(MAP_OFF) toggleMapEnabled(); SCR.set({{ui:'{ui_val}'}})")
                await pg.wait_for_timeout(250)
                iss_on = await pg.evaluate(UI_SCALE_CHECK)
                await pg.evaluate("if(!MAP_OFF) toggleMapEnabled()")
                await pg.wait_for_timeout(200)
                iss_off = await pg.evaluate(UI_SCALE_CHECK)
                check(
                    f'1280x720 {lang} ui={ui_val}%: no clipped/covered header, DOCK or status text',
                    not iss_on and not iss_off and not pg.er,
                    (iss_on, iss_off, pg.er),
                )
            if lang == 'ar':
                html = await pg.evaluate("buildAiReportHtml(getClientMeta(),runAiInterpretation())")
                check('report keeps the simulation notice', 'محاكاة' in html and 'ليست نتائج ميدانية' in html)
            await pg.context.close()

        await b.close()


asyncio.run(main())
print('\nfailed:', bad or 'none', flush=True)
sys.exit(1 if bad else 0)
