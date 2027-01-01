/*
 * ============================================================================
 *  ERT OS 4000 — Complete 10-Array Arduino Firmware (Uno R3 / Mega 2560)
 *  File:    firmware/arduino_ert4000/arduino_ert4000.ino
 *  Baud:    115200 bps (8N1)
 *  Safety:  STRICT LOW-VOLTAGE BENCH / READ_ONLY DIAGNOSTIC ARCHITECTURE
 *           - NO high-voltage (1200V) commands or unguarded relay drivers.
 *           - Persistent FAULT_LATCHED (NEVER auto-clears; manual reset only).
 *           - Readings are explicitly tagged BENCH_SIM or ADC_LOW_V (<=5V).
 *
 *  Supported Arrays (ALL 10):
 *    full_matrix, wenner, wenner_beta, wenner_gamma, schlumberger,
 *    dipole, pole_dipole, pole_pole, gradient, square
 * ============================================================================
 */

#include <Arduino.h>
#include <math.h>

// -------- Configuration --------
#define FW_VERSION        "1.1.0"
#define DEVICE_SN         "ERT-ARD-0001"
#define SERIAL_BAUD       115200UL

// Set to 1 only when wired to a SAFE <=5V bench resistor/soil-box divider
// on A0 (V_M), A1 (V_N), A2 (I_shunt). Keep 0 for pure geometry/protocol sim.
#define USE_REAL_ADC      0

// Safe low-voltage bench pins (Uno R3 & Mega 2560 compatible)
#define PIN_ADC_VM        A0
#define PIN_ADC_VN        A1
#define PIN_ADC_ISHUNT    A2
#define PIN_STATUS_LED    LED_BUILTIN
#define PIN_FAULT_IN      2     // Active-LOW optional E-stop / fault input (INPUT_PULLUP)

// 4-bit CD74HC4067 address bus (optional low-voltage bench multiplexer)
#define PIN_MUX_S0        4
#define PIN_MUX_S1        5
#define PIN_MUX_S2        6
#define PIN_MUX_S3        7

// -------- Array IDs --------
enum ArrayId : uint8_t {
  ARR_FULL_MATRIX = 0,
  ARR_WENNER,
  ARR_WENNER_BETA,
  ARR_WENNER_GAMMA,
  ARR_SCHLUMBERGER,
  ARR_DIPOLE,
  ARR_POLE_DIPOLE,
  ARR_POLE_POLE,
  ARR_GRADIENT,
  ARR_RECIPROCAL,
  ARR_SQUARE,
  ARR_COUNT
};

struct Quad {
  uint8_t a, b, m, n; // 1-based electrode indices; 0 = remote infinity (∞)
  uint8_t tag;        // sub-array tag for full_matrix
};

// -------- Runtime State --------
static ArrayId  g_arr       = ARR_WENNER;
static uint8_t  g_numElec   = 16;     // 4..64 electrodes
static float    g_spacingM  = 2.0f;   // unit spacing 'a' in meters
static uint16_t g_stepIdx   = 0;
static bool     g_running   = false;
static bool     g_faultLatch = false; // Persistent latch — never auto-clears
static char     g_cmdBuf[64];
static uint8_t  g_cmdLen    = 0;
static uint32_t g_lastBeat  = 0;

// -------- Array Names (Flash strings to save Uno SRAM) --------
static const __FlashStringHelper* arrayName(ArrayId id) {
  switch (id) {
    case ARR_FULL_MATRIX:  return F("full_matrix");
    case ARR_WENNER:       return F("wenner");
    case ARR_WENNER_BETA:  return F("wenner_beta");
    case ARR_WENNER_GAMMA: return F("wenner_gamma");
    case ARR_SCHLUMBERGER: return F("schlumberger");
    case ARR_DIPOLE:       return F("dipole");
    case ARR_POLE_DIPOLE:  return F("pole_dipole");
    case ARR_POLE_POLE:    return F("pole_pole");
    case ARR_GRADIENT:     return F("gradient");
    case ARR_RECIPROCAL:   return F("reciprocal");
    case ARR_SQUARE:       return F("square");
    default:               return F("wenner");
  }
}

static bool parseArray(const char* s, ArrayId &out) {
  if (!strcmp(s, "full_matrix"))  { out = ARR_FULL_MATRIX;  return true; }
  if (!strcmp(s, "wenner"))       { out = ARR_WENNER;       return true; }
  if (!strcmp(s, "wenner_beta"))  { out = ARR_WENNER_BETA;  return true; }
  if (!strcmp(s, "wenner_gamma")) { out = ARR_WENNER_GAMMA; return true; }
  if (!strcmp(s, "schlum") || !strcmp(s, "schlumberger")) { out = ARR_SCHLUMBERGER; return true; }
  if (!strcmp(s, "dipole"))       { out = ARR_DIPOLE;       return true; }
  if (!strcmp(s, "pole_dipole"))  { out = ARR_POLE_DIPOLE;  return true; }
  if (!strcmp(s, "pole_pole"))    { out = ARR_POLE_POLE;    return true; }
  if (!strcmp(s, "gradient"))     { out = ARR_GRADIENT;     return true; }
  if (!strcmp(s, "reciprocal"))   { out = ARR_RECIPROCAL;   return true; }
  if (!strcmp(s, "square"))       { out = ARR_SQUARE;       return true; }
  return false;
}

// -------- Exact Geometric Factor K (2*pi / (1/AM - 1/BM - 1/AN + 1/BN)) --------
static float invDist(uint8_t e1, uint8_t e2, float aM) {
  if (e1 == 0 || e2 == 0) return 0.0f; // Remote electrode at infinity
  int16_t d = (int16_t)e1 - (int16_t)e2;
  if (d < 0) d = -d;
  if (d == 0) return 0.0f;
  return 1.0f / ((float)d * aM);
}

static float computeK(const Quad &q, float aM) {
  float denom = invDist(q.a, q.m, aM)
              - invDist(q.b, q.m, aM)
              - invDist(q.a, q.n, aM)
              + invDist(q.b, q.n, aM);
  float g = fabsf(denom);
  if (g < 1e-9f) return 1e9f;
  return (2.0f * (float)M_PI) / g;
}

// -------- On-the-Fly Quadrupole Generator in the order of index.html workOrder() EXACTLY --------
// (1.1.0: before it the order was that of the depth). Checked by tests/firmware_order.py. Matches count, order of the readings and of A,B,M,N, deduplication, and fallback for ALL 10 arrays (N=4..64) with ZERO RAM table!
static bool isSameQuad(uint8_t a1, uint8_t b1, uint8_t m1, uint8_t n1,
                       uint8_t a2, uint8_t b2, uint8_t m2, uint8_t n2) {
  return a1 == a2 && b1 == b2 && m1 == m2 && n1 == n2;
}

static bool getQuadAt(ArrayId arr, uint8_t N, uint16_t target, Quad &out) {
  uint16_t idx = 0;
  uint8_t L = (N > 0) ? (N - 1) : 0;

  // Phase-aware zero-RAM duplicate detector: checks if (a,b,m,n) was already emitted in an earlier loop of the same array
  auto emitCore = [&](uint8_t a, uint8_t b, uint8_t m, uint8_t n, uint8_t tag, uint8_t curPhase, bool skipDupCheck) -> bool {
    if (a > N || b > N || m > N || n > N) return false;
    if (!skipDupCheck && curPhase > 0) {
      // Check against earlier phases using deterministic replay
      auto hitsEarlier = [&](uint8_t ea, uint8_t eb, uint8_t em, uint8_t en) -> bool {
        return isSameQuad(a, b, m, n, ea, eb, em, en);
      };
      if (arr == ARR_FULL_MATRIX) {
        if (curPhase >= 1) { // WN
          for (uint8_t nn = 1; 3 * nn <= L; nn++)
            for (uint8_t aa = 1; aa + 3 * nn <= N; aa++)
              if (hitsEarlier(aa, aa + 3 * nn, aa + nn, aa + 2 * nn)) return false;
        }
        if (curPhase >= 2) { // DP
          for (uint8_t s = 1; 3 * s <= L; s = (uint8_t)(s * 2))
            for (uint8_t nn = 1; nn <= (s == 1 ? 10 : 6) && (uint16_t)(nn + 2) * s <= L; nn++)
              for (uint8_t bb = 1; bb + (uint16_t)(nn + 2) * s <= N; bb = (uint8_t)(bb + s))
                if (hitsEarlier(bb + s, bb, bb + (nn + 1) * s, bb + (nn + 2) * s)) return false;
        }
        if (curPhase >= 3) { // SC
          for (uint8_t s = 1; 3 * s <= L; s = (uint8_t)(s * 2))
            for (uint8_t nn = 1; nn <= 10 && (uint16_t)(2 * nn + 1) * s <= L; nn++)
              for (uint8_t aa = 1; aa + (uint16_t)(2 * nn + 1) * s <= N; aa = (uint8_t)(aa + s))
                if (hitsEarlier(aa, aa + (2 * nn + 1) * s, aa + nn * s, aa + (nn + 1) * s)) return false;
        }
      }
      if (arr == ARR_FULL_MATRIX && curPhase == 3) {
        // Also avoid duplicate GR across the 3 span sizes (min(L,12), min(L,18), L)
        // Handled explicitly in genGradient below.
      }
    }
    if (idx == target) { out = { a, b, m, n, tag }; return true; }
    idx++;
    return false;
  };

  auto genWenner = [&](uint8_t tag, uint8_t ph) -> bool {
    for (uint8_t n = 1; 3 * n <= L; n++)
      for (uint8_t a = 1; a + 3 * n <= N; a++)
        if (emitCore(a, a + 3 * n, a + n, a + 2 * n, tag, ph, ph == 0)) return true;
    return false;
  };

  auto genWennerBeta = [&]() -> bool {
    for (uint8_t n = 1; 3 * n <= L; n++)
      for (uint8_t b = 1; b + 3 * n <= N; b++)
        if (emitCore(b + n, b, b + 2 * n, b + 3 * n, 2, 0, true)) return true;
    return false;
  };

  auto genWennerGamma = [&]() -> bool {
    for (uint8_t n = 1; 3 * n <= L; n++)
      for (uint8_t a = 1; a + 3 * n <= N; a++)
        if (emitCore(a, a + 2 * n, a + n, a + 3 * n, 3, 0, true)) return true;
    return false;
  };

  // A-B stands still while M-N walks away from it, then A-B moves one place
  auto genDipole = [&](uint8_t tag, uint8_t ph, uint8_t maxN1, uint8_t maxNS) -> bool {
    for (uint8_t s = 1; 3 * s <= L; s = (uint8_t)(s * 2)) {
      uint8_t lim = (s == 1) ? maxN1 : maxNS;
      for (uint8_t b = 1; b + 3 * s <= N; b = (uint8_t)(b + s))
        for (uint8_t n = 1; n <= lim && (uint16_t)b + (uint16_t)(n + 2) * s <= N; n++)
          if (emitCore(b + s, b, b + (n + 1) * s, b + (n + 2) * s, tag, ph, ph == 0)) return true;
    }
    return false;
  };

  // M-N stands still in the middle while A and B open, then M-N moves one place
  auto genSchlum = [&](uint8_t tag, uint8_t ph) -> bool {
    for (uint8_t s = 1; 3 * s <= L; s = (uint8_t)(s * 2))
      for (uint8_t m = (uint8_t)(1 + s); m + 2 * s <= N; m = (uint8_t)(m + s))
        for (uint8_t n = 1; n <= 10 && n * s < m && (uint16_t)m + (uint16_t)(n + 1) * s <= N; n++)
          if (emitCore((uint8_t)(m - n * s), (uint8_t)(m + (n + 1) * s), m, (uint8_t)(m + s), tag, ph, ph == 0)) return true;
    return false;
  };

  auto genGradient = [&](uint8_t tag, uint8_t ph) -> bool {
    uint8_t sps[3] = { (uint8_t)(L < 12 ? L : 12), (uint8_t)(L < 18 ? L : 18), L };
    for (uint8_t i = 0; i < 3; i++) {
      uint8_t sp = sps[i];
      if (sp < 4) continue;
      uint8_t step = (uint8_t)((sp / 3) > 2 ? (sp / 3) : 2);
      for (uint8_t a = 1; a + sp <= N; a = (uint8_t)(a + step)) {
        for (uint8_t m = (uint8_t)(a + 1); m + 1 < a + sp; m++) {
          bool dup = false;
          // Deduplicate against earlier span indices i2 < i
          for (uint8_t i2 = 0; i2 < i && !dup; i2++) {
            uint8_t sp2 = sps[i2];
            if (sp2 < 4 || sp2 != sp) continue;
            // Same span repeats the exact same (a, a+sp, m, m+1)
            dup = true;
          }
          if (!dup && emitCore(a, (uint8_t)(a + sp), m, (uint8_t)(m + 1), tag, ph, ph == 0)) return true;
        }
      }
    }
    return false;
  };

  // B stays far away. Forward: A stands still while M-N walks away, along the line; then the reverse from the other end
  auto genPoleDipole = [&]() -> bool {
    for (uint8_t s = 1; 2 * s <= L; s = (uint8_t)(s * 2)) {
      uint8_t lim = (s == 1) ? 10 : 6;
      for (uint8_t p = 1; p + 2 * s <= N; p = (uint8_t)(p + s))
        for (uint8_t n = 1; n <= lim && (uint16_t)p + (uint16_t)(n + 1) * s <= N; n++)
          if (emitCore(p, 0, (uint8_t)(p + n * s), (uint8_t)(p + (n + 1) * s), 6, 0, true)) return true; // PDF
      for (int16_t q = (int16_t)(1 + (L / s) * s); q - 2 * s >= 1; q -= s)
        for (uint8_t n = 1; n <= lim && q - (int16_t)(n + 1) * s >= 1; n++)
          if (emitCore((uint8_t)q, 0, (uint8_t)(q - n * s), (uint8_t)(q - (n + 1) * s), 6, 0, true)) return true; // PDR
    }
    return false;
  };

  // B and N stay far away: A stands still while M walks to the end of the line
  auto genPolePole = [&]() -> bool {
    for (uint8_t a = 1; a < N; a++)
      for (uint8_t m = (uint8_t)(a + 1); m <= N; m++)
        if (emitCore(a, 0, m, 0, 7, 0, true)) return true;
    return false;
  };

  auto genReciprocal = [&]() -> bool {
    // Mirrors JS: [...arrayQuads('wenner', count), ...arrayQuads('dipole', count).filter(q => q.lvl <= 6)]
    // each followed by swapped (m, n, a, b)
    for (uint8_t n = 1; 3 * n <= L; n++)
      for (uint8_t a = 1; a + 3 * n <= N; a++) {
        uint8_t b = (uint8_t)(a + 3 * n), m = (uint8_t)(a + n), nn = (uint8_t)(a + 2 * n);
        if (emitCore(a, b, m, nn, 1, 0, true)) return true;
        if (emitCore(m, nn, a, b, 10, 0, true)) return true;
      }
    for (uint8_t s = 1; 3 * s <= L; s = (uint8_t)(s * 2))
      for (uint8_t n = 1; n <= 6 && (uint16_t)(n + 2) * s <= L; n++)
        for (uint8_t b = 1; b + (uint16_t)(n + 2) * s <= N; b = (uint8_t)(b + s)) {
          uint8_t a = (uint8_t)(b + s), m = (uint8_t)(b + (n + 1) * s), nn = (uint8_t)(b + (n + 2) * s);
          if (emitCore(a, b, m, nn, 5, 0, true)) return true;
          if (emitCore(m, nn, a, b, 10, 0, true)) return true;
        }
    return false;
  };

  auto genSquare = [&]() -> bool {
    for (uint8_t i = 1; i + 3 <= N; i += 2) {
      if (emitCore(i, i + 1, i + 2, i + 3, 9, 0, true)) return true;
      if (emitCore(i, i + 2, i + 1, i + 3, 9, 0, true)) return true;
      if (emitCore(i, i + 3, i + 1, i + 2, 9, 0, true)) return true;
    }
    return false;
  };

  switch (arr) {
    case ARR_WENNER:       if (genWenner(1, 0)) return true; break;
    case ARR_WENNER_BETA:  if (genWennerBeta()) return true; break;
    case ARR_WENNER_GAMMA: if (genWennerGamma()) return true; break;
    case ARR_SCHLUMBERGER: if (genSchlum(4, 0)) return true; break;
    case ARR_DIPOLE:       if (genDipole(5, 0, 10, 6)) return true; break;
    case ARR_POLE_DIPOLE:  if (genPoleDipole()) return true; break;
    case ARR_POLE_POLE:    if (genPolePole()) return true; break;
    case ARR_GRADIENT:     if (genGradient(8, 0)) return true; break;
    case ARR_RECIPROCAL:   if (genReciprocal()) return true; break;
    case ARR_SQUARE:       if (genSquare()) return true; break;
    case ARR_FULL_MATRIX:
      if (genWenner(1, 0))       return true;
      if (genDipole(5, 1, 10, 6)) return true;
      if (genSchlum(4, 2))       return true;
      if (genGradient(8, 3))     return true;
      break;
    default: return false;
  }
  // Exact fallback matching JS line: if(!out.length) add('WN', 1, 1, count, 2, 3, L/2);
  if (idx == 0 && target == 0 && N >= 4) {
    out = { 1, N, 2, 3, 1 };
    return true;
  }
  return false;
}

static void selectMuxChannel(uint8_t ch) {
  digitalWrite(PIN_MUX_S0, (ch >> 0) & 1);
  digitalWrite(PIN_MUX_S1, (ch >> 1) & 1);
  digitalWrite(PIN_MUX_S2, (ch >> 2) & 1);
  digitalWrite(PIN_MUX_S3, (ch >> 3) & 1);
}

// -------- Safe Measurement (BENCH_SIM or <=5V ADC Bench Mode) --------
static void emitReading(const Quad &q) {
  float K = computeK(q, g_spacingM);
  float I_mA = 30.0f;
  float dV_mV = 0.0f;
  float rhoA = 100.0f;
  const __FlashStringHelper* srcTag = F("BENCH_SIM");

#if USE_REAL_ADC
  // Safe low-voltage bench reading (<=5V divider across R_shunt = 100 ohm)
  if (q.a > 0) selectMuxChannel((uint8_t)(q.a - 1) & 0x0F);
  delayMicroseconds(500);
  int rawM = analogRead(PIN_ADC_VM);
  int rawN = analogRead(PIN_ADC_VN);
  int rawI = analogRead(PIN_ADC_ISHUNT);
  float vM = (rawM * 5000.0f) / 1023.0f; // mV
  float vN = (rawN * 5000.0f) / 1023.0f; // mV
  float vShunt = (rawI * 5000.0f) / 1023.0f;
  I_mA = vShunt / 100.0f; // 100 ohm shunt resistor -> mA
  dV_mV = fabsf(vM - vN);
  rhoA = (I_mA > 0.05f) ? (K * dV_mV / I_mA) : 0.0f;
  srcTag = F("ADC_LOW_V");
#else
  // Deterministic homogeneous 100 ohm-m reference forward check
  rhoA = 100.0f;
  dV_mV = (fabsf(K) > 0.01f) ? (rhoA * I_mA / fabsf(K)) : 0.0f;
#endif

  Serial.print(F("DATA,"));
  Serial.print(arrayName(g_arr)); Serial.print(',');
  Serial.print(g_stepIdx);        Serial.print(',');
  Serial.print(q.a);              Serial.print(',');
  Serial.print(q.b);              Serial.print(',');
  Serial.print(q.m);              Serial.print(',');
  Serial.print(q.n);              Serial.print(',');
  Serial.print(K, 2);             Serial.print(',');
  Serial.print(I_mA, 2);          Serial.print(',');
  Serial.print(dV_mV, 2);         Serial.print(',');
  Serial.print(rhoA, 2);          Serial.print(',');
  Serial.println(srcTag);
}

static void printStatus() {
  Serial.print(F("STATUS,ARR="));
  Serial.print(arrayName(g_arr));
  Serial.print(F(",N="));     Serial.print(g_numElec);
  Serial.print(F(",A="));     Serial.print(g_spacingM, 2);
  Serial.print(F(",STEP="));  Serial.print(g_stepIdx);
  Serial.print(F(",RUN="));   Serial.print(g_running ? 1 : 0);
  Serial.print(F(",FAULT=")); Serial.print(g_faultLatch ? F("FAULT_LATCHED") : F("OK"));
  Serial.print(F(",MODE="));  Serial.println(USE_REAL_ADC ? F("ADC_LOW_V") : F("READ_ONLY_BENCH_SIM"));
}

static void handleCommand(char* line) {
  // Trim leading/trailing spaces
  while (*line == ' ' || *line == '\t') line++;
  size_t n = strlen(line);
  while (n > 0 && (line[n - 1] == ' ' || line[n - 1] == '\t' || line[n - 1] == '\r')) line[--n] = '\0';
  if (n == 0) return;

  if (!strcasecmp(line, "IDENT?") || !strcasecmp(line, "IDENT")) {
    Serial.print(F("ERT4000-MCU FW=")); Serial.print(F(FW_VERSION));
    Serial.print(F(" SN=")); Serial.print(F(DEVICE_SN));
    Serial.println(F(" MODE=READ_ONLY_BENCH ALL10=OK"));
    return;
  }
  if (!strcasecmp(line, "PING")) {
    Serial.println(F("PONG"));
    return;
  }
  if (!strcasecmp(line, "STATUS?")) {
    printStatus();
    return;
  }
  if (!strcasecmp(line, "ARRAYS?")) {
    Serial.println(F("ARRAYS,full_matrix,wenner,wenner_beta,wenner_gamma,schlum,dipole,pole_dipole,pole_pole,gradient,reciprocal,square"));
    return;
  }
  if (!strncasecmp(line, "ARRAY=", 6)) {
    ArrayId id;
    if (parseArray(line + 6, id)) {
      g_arr = id; g_stepIdx = 0; g_running = false;
      Serial.print(F("OK,ARRAY=")); Serial.println(arrayName(g_arr));
    } else {
      Serial.println(F("ERR,UNKNOWN_ARRAY"));
    }
    return;
  }
  if (!strncasecmp(line, "SET_N=", 6)) {
    int v = atoi(line + 6);
    if (v >= 4 && v <= 64) { g_numElec = (uint8_t)v; g_stepIdx = 0; Serial.print(F("OK,N=")); Serial.println(g_numElec); }
    else if (v > 64) Serial.println(F("ERR,N_EXCEEDS_MAX_64: maximum supported electrode count is 64 (valid range 4..64)"));
    else Serial.println(F("ERR,N_BELOW_MIN_4: minimum supported electrode count is 4 (valid range 4..64)"));
    return;
  }
  if (!strncasecmp(line, "SET_A=", 6)) {
    float v = (float)atof(line + 6);
    if (v >= 0.1f && v <= 100.0f) { g_spacingM = v; Serial.print(F("OK,A=")); Serial.println(g_spacingM, 2); }
    else Serial.println(F("ERR,A_RANGE"));
    return;
  }
  if (!strcmp(line, "CLEAR_FAULT=MANUAL_OK")) {
    if (digitalRead(PIN_FAULT_IN) == LOW) {
      Serial.println(F("ERR,FAULT_INPUT_STILL_ACTIVE"));
    } else {
      g_faultLatch = false;
      Serial.println(F("OK,FAULT_CLEARED_MANUAL"));
    }
    return;
  }
  if (g_faultLatch) {
    Serial.println(F("ERR,FAULT_LATCHED"));
    return;
  }
  if (!strcasecmp(line, "STEP") || !strcasecmp(line, "READ?")) {
    Quad q;
    if (getQuadAt(g_arr, g_numElec, g_stepIdx, q)) {
      emitReading(q);
      g_stepIdx++;
    } else {
      Serial.println(F("DONE"));
      g_running = false;
    }
    return;
  }
  if (!strcasecmp(line, "START")) {
    g_running = true;
    Serial.println(F("OK,STARTED"));
    return;
  }
  if (!strcasecmp(line, "PAUSE") || !strcasecmp(line, "STOP")) {
    g_running = false;
    Serial.println(F("OK,PAUSED"));
    return;
  }
  if (!strcasecmp(line, "RESET_SCAN")) {
    g_running = false; g_stepIdx = 0;
    Serial.println(F("OK,RESET"));
    return;
  }
  // Block any unsafe/unknown HV commands
  Serial.println(F("ERR,BLOCKED_READ_ONLY_OR_UNKNOWN"));
}

void setup() {
  pinMode(PIN_STATUS_LED, OUTPUT);
  pinMode(PIN_FAULT_IN, INPUT_PULLUP);
  pinMode(PIN_MUX_S0, OUTPUT);
  pinMode(PIN_MUX_S1, OUTPUT);
  pinMode(PIN_MUX_S2, OUTPUT);
  pinMode(PIN_MUX_S3, OUTPUT);
  Serial.begin(SERIAL_BAUD);
  // Brief boot banner so host immediately sees a live board
  Serial.print(F("READY,ERT4000-MCU,FW="));
  Serial.print(F(FW_VERSION));
  Serial.print(F(",SN="));
  Serial.println(F(DEVICE_SN));
}

void loop() {
  // Monitor hardware fault input (latches permanently until manual clear)
  if (digitalRead(PIN_FAULT_IN) == LOW && !g_faultLatch) {
    g_faultLatch = true;
    g_running = false;
    Serial.println(F("ALARM,FAULT_LATCHED"));
  }

  // Non-blocking serial line parser
  while (Serial.available() > 0) {
    char c = (char)Serial.read();
    if (c == '\n') {
      g_cmdBuf[g_cmdLen] = '\0';
      handleCommand(g_cmdBuf);
      g_cmdLen = 0;
    } else if (c != '\r' && g_cmdLen < sizeof(g_cmdBuf) - 1) {
      g_cmdBuf[g_cmdLen++] = c;
    }
  }

  // Periodic scan emission when running (every 450 ms)
  uint32_t now = millis();
  if (g_running && !g_faultLatch && (now - g_lastBeat >= 450UL)) {
    g_lastBeat = now;
    digitalWrite(PIN_STATUS_LED, !digitalRead(PIN_STATUS_LED));
    Quad q;
    if (getQuadAt(g_arr, g_numElec, g_stepIdx, q)) {
      emitReading(q);
      g_stepIdx++;
    } else {
      g_running = false;
      Serial.println(F("DONE"));
    }
  }
}
