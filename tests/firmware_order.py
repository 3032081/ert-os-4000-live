"""The board walks along the line exactly as the program: the sketch is built with a stand-in for Arduino and its list is compared with workOrder."""
import os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bad = []
STUB = r"""#pragma once
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <strings.h>
#include <cstdlib>
#include <cmath>
typedef char __FlashStringHelper;
#define F(x) (x)
#define A0 0
#define A1 1
#define A2 2
#define LED_BUILTIN 13
#define OUTPUT 1
#define INPUT_PULLUP 2
#define LOW 0
#define HIGH 1
inline void pinMode(int,int){} inline void digitalWrite(int,int){} inline int digitalRead(int){return 1;} inline int analogRead(int){return 0;} inline void delayMicroseconds(int){} inline uint32_t millis(){return 0;}
struct Ser{ void begin(unsigned long){} int available(){return 0;} int read(){return -1;} template<class T> void print(T){} template<class T> void print(T,int){} template<class T> void println(T){} template<class T> void println(T,int){} }; static Ser Serial;
"""
MAIN = r"""
int main(){ const char* K[]={"full_matrix","wenner","wenner_beta","wenner_gamma","schlum","dipole","pole_dipole","pole_pole","gradient","reciprocal"}; int C[]={4,8,16,24,32,48,64};
  for(const char* k: K) for(int n: C){ if(!strcmp(k,"full_matrix") && n>32) continue; ArrayId id; parseArray(k,id); printf("%s %d",k,n); Quad q; for(uint16_t i=0; getQuadAt(id,n,i,q); i++) printf(" %d-%d-%d-%d",q.a,q.b,q.m,q.n); printf("\n"); } }
"""
with tempfile.TemporaryDirectory() as d:
    open(d + '/Arduino.h', 'w').write(STUB); open(d + '/t.cpp', 'w').write('#include "%s/firmware/arduino_ert4000/arduino_ert4000.ino"\n%s' % (ROOT, MAIN))
    subprocess.run(['g++', '-std=c++17', '-O2', '-w', '-I', d, d + '/t.cpp', '-o', d + '/t'], check=True)
    board = {tuple(l.split(' ')[:2]): l.split(' ')[2:] for l in subprocess.run([d + '/t'], capture_output=True, text=True, check=True).stdout.splitlines()}
with sync_playwright() as pw:
    b = pw.chromium.launch(); p = b.new_page(viewport=dict(width=1366, height=768)); err = []; p.on('pageerror', lambda e: err.append(str(e))); p.route('http**://**/*', lambda r: r.abort()); p.goto('file://' + ROOT + '/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000); p.evaluate("enterApp('new_gps')"); p.wait_for_timeout(600)
    for (k, n), got in board.items():
        want = p.evaluate("([k,n]) => workOrder(k, n).map(q => [q.a,q.b,q.m,q.n].join('-'))", [k, int(n)]); same = got == want; print('ok  ' if same else 'FAIL', k, n, len(want))
        if not same: bad.append(k + ' ' + n); print('  board', got[:8], len(got), 'program', want[:8])
    # a board with another order is told to the user, one with the same order is not
    SEND = "L => L.forEach((r, i) => MCU_HUB.ingestBenchLine(['DATA',S.arr,i+1,r.a,r.b,r.m,r.n,12.5,30,40,100,'BENCH_SIM'].join(',')))"
    p.evaluate("selArray.value='dipole';S.arr='dipole';rebuildSurvey(false);setOpMode('operational')"); p.evaluate("window._q=S.readings.slice();(" + SEND + ")(_q.slice(0,6))"); one = p.evaluate("MCU_HUB.getBenchStats().other")
    p.evaluate("resetSurveyScan();(" + SEND + ")([..._q].sort((a,b)=>a.z-b.z||a.x-b.x).slice(0,6))"); two = p.evaluate("MCU_HUB.getBenchStats().other")
    for name, good in (('the same order: no warning', one is False), ('another order: a warning', two is True), ('no page errors', not err)):
        print('ok  ' if good else 'FAIL', name); bad += [] if good else [name]
    b.close()
print('failed:', bad or 'none'); sys.exit(bool(bad))
