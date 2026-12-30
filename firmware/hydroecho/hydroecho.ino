#include <driver/adc.h>

const int N = 16384, PERIOD_US = 100, TEST_PIN = 25;
static uint16_t a[N], b[N];

void setup() {
  Serial.begin(921600);
  pinMode(TEST_PIN, OUTPUT);
  adc1_config_width(ADC_WIDTH_BIT_12);
  adc1_config_channel_atten(ADC1_CHANNEL_6, ADC_ATTEN_DB_11); // GPIO34 = S1
  adc1_config_channel_atten(ADC1_CHANNEL_7, ADC_ATTEN_DB_11); // GPIO35 = S2
}

void loop() {
  if (Serial.read() != 'c') return;
  uint32_t skew = 0, late = 0, next = micros() + PERIOD_US;
  for (int i = 0; i < N; i++) {
    while ((int32_t)(micros() - next) < 0) {}
    if (micros() - next > 20) late++;
    digitalWrite(TEST_PIN, esp_random() & 1);  // loopback test signal
    uint32_t t0 = micros();
    a[i] = adc1_get_raw(ADC1_CHANNEL_6);
    uint32_t t1 = micros();
    b[i] = adc1_get_raw(ADC1_CHANNEL_7);
    skew += t1 - t0;
    next += PERIOD_US;
  }
  Serial.printf("DATA %.2f %u %d\n", (float)skew / N, late, N);
  Serial.write((uint8_t *)a, sizeof(a));
  Serial.write((uint8_t *)b, sizeof(b));
}
