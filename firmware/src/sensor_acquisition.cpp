#include "sensor_acquisition.h"

#include <driver/gpio.h>
#include <freertos/FreeRTOS.h>
#include <freertos/portmacro.h>
#include <math.h>

static SensorSnapshot g_snapshot = {};
static portMUX_TYPE g_snapshotMux = portMUX_INITIALIZER_UNLOCKED;
static uint8_t g_nextStation = 0;

static void setMuxAddress(uint8_t channel) {
    for (uint8_t bit = 0; bit < 4; ++bit) {
        bool high = (channel & (1U << bit)) != 0;
        bool gpioLevel = TM_MUX_OPTO_INVERTED ? !high : high;
        digitalWrite(TM_MUX_ADDR_GPIO[bit], gpioLevel ? HIGH : LOW);
    }
}

static uint16_t readAdcMilliVoltsAveraged(uint8_t pin) {
    uint32_t total = 0;
    for (uint8_t sample = 0; sample < TM_ADC_SAMPLES; ++sample) {
        total += analogReadMilliVolts(pin);
    }
    return static_cast<uint16_t>(total / TM_ADC_SAMPLES);
}

static float reconstructMuxVoltage(uint16_t adcMilliVolts) {
    float adcVolts = static_cast<float>(adcMilliVolts) / 1000.0f;
    float sensorVolts = adcVolts
        * (TM_MUX_FULL_SCALE_VOLTS / TM_ADC_FULL_SCALE_VOLTS);
    if (sensorVolts < 0.0f) sensorVolts = 0.0f;
    if (sensorVolts > TM_MUX_FULL_SCALE_VOLTS) {
        sensorVolts = TM_MUX_FULL_SCALE_VOLTS;
    }
    return sensorVolts;
}

void sensorAcquisitionBegin() {
    for (uint8_t bit = 0; bit < 4; ++bit) {
        pinMode(TM_MUX_ADDR_GPIO[bit], OUTPUT);
    }
    // Address zero: with the assumed PC817 open-collector stage, a HIGH
    // ESP32 output energizes the optocoupler LED and pulls the MUX line LOW.
    setMuxAddress(0);

    pinMode(TM_PRESSURE_UPPER_ADC_GPIO, INPUT);
    pinMode(TM_PRESSURE_LOWER_ADC_GPIO, INPUT);
    pinMode(TM_STATION_STATUS_ADC_GPIO, INPUT_PULLUP);

    analogReadResolution(12);
    analogSetPinAttenuation(TM_PRESSURE_UPPER_ADC_GPIO, ADC_11db);
    analogSetPinAttenuation(TM_PRESSURE_LOWER_ADC_GPIO, ADC_11db);

    g_nextStation = 0;
    portENTER_CRITICAL(&g_snapshotMux);
    g_snapshot = {};
    portEXIT_CRITICAL(&g_snapshotMux);
}

void sensorAcquisitionScanStep() {
    const uint8_t station = g_nextStation;
    setMuxAddress(station);
    delayMicroseconds(TM_MUX_SETTLE_US);

    const uint16_t upperMilliVolts =
        readAdcMilliVoltsAveraged(TM_PRESSURE_UPPER_ADC_GPIO);
    const uint16_t lowerMilliVolts =
        readAdcMilliVoltsAveraged(TM_PRESSURE_LOWER_ADC_GPIO);

    // The status MUX's final PC817 output is specified active-low and uses
    // the ESP32 internal pull-up. LOW means that the PLC station is active.
    const bool active = digitalRead(TM_STATION_STATUS_ADC_GPIO) == LOW;

    const float upperVoltage = reconstructMuxVoltage(upperMilliVolts);
    const float lowerVoltage = reconstructMuxVoltage(lowerMilliVolts);
    const uint32_t sampledAt = millis();

    portENTER_CRITICAL(&g_snapshotMux);
    g_snapshot.pressureVoltage[station][0] = upperVoltage;
    g_snapshot.pressureVoltage[station][1] = lowerVoltage;
    g_snapshot.pressureSampled[station][0] = true;
    g_snapshot.pressureSampled[station][1] = true;
    g_snapshot.stationActive[station] = active;
    g_snapshot.stationSampleMs[station] = sampledAt;
    ++g_snapshot.scanCount;
    portEXIT_CRITICAL(&g_snapshotMux);

    g_nextStation = static_cast<uint8_t>((station + 1U) % TM_SENSOR_STATIONS);
}

void sensorAcquisitionCopy(SensorSnapshot &destination) {
    portENTER_CRITICAL(&g_snapshotMux);
    destination = g_snapshot;
    portEXIT_CRITICAL(&g_snapshotMux);
}
