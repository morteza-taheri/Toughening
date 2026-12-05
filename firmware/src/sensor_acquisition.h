#pragma once

#include <Arduino.h>
#include <stdint.h>

static const uint8_t TM_SENSOR_STATIONS = 16;
static const uint8_t TM_SENSOR_NOZZLES = 2;

struct SensorSnapshot {
    float pressureVoltage[TM_SENSOR_STATIONS][TM_SENSOR_NOZZLES];
    bool pressureSampled[TM_SENSOR_STATIONS][TM_SENSOR_NOZZLES];
    bool stationActive[TM_SENSOR_STATIONS];
    uint32_t stationSampleMs[TM_SENSOR_STATIONS];
    uint32_t scanCount;
};

// Proposed ESP32 DevKit V1 pin map for this hardware revision.
// ADC inputs are ADC1-only pins (GPIO34/35), input-only and Wi-Fi safe.
static const uint8_t TM_MUX_ADDR_GPIO[4] = {16, 17, 18, 19};
static const uint8_t TM_PRESSURE_UPPER_ADC_GPIO = 34;
static const uint8_t TM_PRESSURE_LOWER_ADC_GPIO = 35;
static const uint8_t TM_STATION_STATUS_ADC_GPIO = 27;

// User-defined front-end range: 0..5 V at the MUX output maps nominally to
// 0..3.3 V at the ESP32 ADC. Calibration is performed in reconstructed
// sensor-side volts (0..5 V), not in the attenuated ADC-node domain.
static const float TM_ADC_FULL_SCALE_VOLTS = 3.3f;
static const float TM_MUX_FULL_SCALE_VOLTS = 5.0f;
static const uint16_t TM_ADC_SAMPLES = 4;
static const uint16_t TM_MUX_SETTLE_US = 500;

// PC817 transistor outputs on the MUX address lines are assumed to be
// open-collector, pulled up on the MUX side. LED ON pulls the address low.
static const bool TM_MUX_OPTO_INVERTED = true;

void sensorAcquisitionBegin();
void sensorAcquisitionScanStep();
void sensorAcquisitionCopy(SensorSnapshot &destination);
