// Prepares the iOS project that `npx cap add ios` has just made: node scripts/configure-ios.mjs (in apps/ios)
// The project itself is never committed. Every change stops with an error when the template is not what it expects.
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve('ios/App'), app = path.join(root, 'App');
const read = f => fs.readFileSync(f, 'utf8');
function change(file, from, to) {
  const t = read(file); if (!(from instanceof RegExp ? from.test(t) : t.includes(from))) throw new Error(`Not found in ${path.basename(file)}: ${from}`);
  fs.writeFileSync(file, t.replace(from, to));
}

// 1. Our window instead of the plain one of Capacitor
const delegate = path.join(app, 'AppDelegate.swift');
if (!read(delegate).includes('import Capacitor')) throw new Error('AppDelegate.swift does not import Capacitor');
fs.writeFileSync(delegate, 'import WebKit\n' + read(delegate) + read('native/ErtViewController.swift'));
change(path.join(app, 'Base.lproj/Main.storyboard'), 'customClass="CAPBridgeViewController" customModule="Capacitor"', 'customClass="ErtWindowController" customModule="App" customModuleProvider="target"');
// Capacitor 8 opens its window in SceneDelegate.swift, not from the storyboard: the name must change there too
change(path.join(app, 'SceneDelegate.swift'), /\bCAPBridgeViewController\b/g, 'ErtWindowController');

// 2. What the program uses, with the reason iOS shows before it asks. iOS stops an app that asks without a reason.
const why = {
  en: {
    NSLocationWhenInUseUsageDescription: 'Your position is used to place the survey line on the map.',
    NSMicrophoneUsageDescription: 'The microphone is used only when you dictate a question to the assistant.',
    NSSpeechRecognitionUsageDescription: 'Speech is turned into text only when you dictate a question to the assistant.',
    NSMotionUsageDescription: 'The compass is used to read the direction of the survey line.'
  },
  ar: {
    NSLocationWhenInUseUsageDescription: 'يُستخدم موقعك لوضع خط المسح على الخريطة.',
    NSMicrophoneUsageDescription: 'يُستخدم الميكروفون فقط عندما تُملي سؤالًا على المساعد.',
    NSSpeechRecognitionUsageDescription: 'يُحوَّل الكلام إلى نص فقط عندما تُملي سؤالًا على المساعد.',
    NSMotionUsageDescription: 'تُستخدم البوصلة لقراءة اتجاه خط المسح.'
  }
};
const plist = path.join(app, 'Info.plist');
change(plist, /<\/dict>\s*<\/plist>\s*$/, Object.entries(why.en).map(([k, v]) => `\t<key>${k}</key>\n\t<string>${v}</string>\n`).join('') + '</dict>\n</plist>\n');

// 3. The same reasons in Arabic and English, each on a device in that language
const project = path.join(root, 'App.xcodeproj/project.pbxproj');
const id = n => 'E4000000000000000000000' + n; // 24 hexadecimal digits, as Xcode writes them
const langs = Object.keys(why);
for (const l of langs) {
  fs.mkdirSync(path.join(app, `${l}.lproj`), { recursive: true });
  fs.writeFileSync(path.join(app, `${l}.lproj/InfoPlist.strings`), Object.entries(why[l]).map(([k, v]) => `"${k}" = "${v}";\n`).join(''));
}
change(project, '/* Begin PBXBuildFile section */\n', m => `${m}\t\t${id(1)} /* InfoPlist.strings in Resources */ = {isa = PBXBuildFile; fileRef = ${id(2)} /* InfoPlist.strings */; };\n`);
change(project, '/* Begin PBXFileReference section */\n', m => m + langs.map((l, i) => `\t\t${id(3 + i)} /* ${l} */ = {isa = PBXFileReference; lastKnownFileType = text.plist.strings; name = ${l}; path = ${l}.lproj/InfoPlist.strings; sourceTree = "<group>"; };\n`).join(''));
change(project, '/* Begin PBXVariantGroup section */\n', m => `${m}\t\t${id(2)} /* InfoPlist.strings */ = {\n\t\t\tisa = PBXVariantGroup;\n\t\t\tchildren = (\n${langs.map((l, i) => `\t\t\t\t${id(3 + i)} /* ${l} */,\n`).join('')}\t\t\t);\n\t\t\tname = InfoPlist.strings;\n\t\t\tsourceTree = "<group>";\n\t\t};\n`);
change(project, /(isa = PBXResourcesBuildPhase;[\s\S]*?files = \(\n)/, (_, m) => `${m}\t\t\t\t${id(1)} /* InfoPlist.strings in Resources */,\n`);
change(project, /(children = \(\n)([^)]*\/\* AppDelegate\.swift \*\/,\n)/, (_, a, b) => `${a}\t\t\t\t${id(2)} /* InfoPlist.strings */,\n${b}`);
change(project, /(knownRegions = \(\n)/, (_, m) => `${m}\t\t\t\tar,\n`);

// 4. The icon of the program (icon.svg, drawn once at 1024 without transparency, as iOS asks)
const icons = path.join(app, 'Assets.xcassets/AppIcon.appiconset'), pngs = fs.readdirSync(icons).filter(f => f.endsWith('.png'));
if (!pngs.length) throw new Error('No icon in the template');
for (const f of pngs) fs.copyFileSync('icon-1024.png', path.join(icons, f));
console.log(`iOS project ready: window, ${Object.keys(why.en).length} reasons in ${langs.join(' and ')}, ${pngs.length} icon file(s)`);
