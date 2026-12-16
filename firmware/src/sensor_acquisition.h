#pragma once

#include <Arduino.h>
#include <stdint.h>

static const uint8_t TM_SENSOR_STATIONS = 16;
static const uint8_t TM_SENSOR_NOZZLES = 2;
static const uint8_t TM_SHARED_TEMPERATURES = 2;

struct SensorSnapshot {
    float pressureVoltage[TM_SENSOR_STATIONS][TM_SENSOR_NOZZLES];
    bool pressureSampled[TM_SENSOR_STATIONS][TM_SENSOR_NOZZLES];
    bool stationActive[TM_SENSOR_STATIONS];
    uint32_t stationSampleMs[TM_SENSOR_STATIONS];

    float temperatureC[TM_SHARED_TEMPERATURES];
    bool temperatureConfigured[TM_SHARED_TEMPERATURES];
    bool temperatureValid[TM_SHARED_TEMPERATURES];
    uint32_t temperatureSampleMs[TM_SHARED_TEMPERATURES];

    uint32_t scanCount;
};

// Selected ESP32 DevKit V1 signal allocation, matching the current PCB net map.
// Electrical/physical bench qualification is still required before field wiring.
static const uint8_t TM_MUX_ADDR_GPIO[4] = {16, 17, 18, 19};
static const uint8_t TM_PRESSURE_UPPER_ADC_GPIO = 34;
static const uint8_t TM_PRESSURE_LOWER_ADC_GPIO = 35;
static const uint8_t TM_STATION_STATUS_GPIO = 27;
static const uint8_t TM_DS18B20_DATA_GPIO = 25;
static const uint8_t TM_DIGITAL_INPUT_GPIO[3] = {32, 33, 36};
static const uint8_t TM_DIGITAL_OUTPUT_GPIO[3] = {13, 14, 26};
static const uint8_t TM_I2C_SDA_GPIO = 21;
static const uint8_t TM_I2C_SCL_GPIO = 22;
// Current direct status path: active PLC pulls MUX COM LOW, turning U4's LED
// off; U4 releases GPIO27 and R50 pulls it HIGH. GPIO27 HIGH means active station;
// GPIO27 LOW means inactive.

// DS18B20 ROMs must be filled with the two discovered 8-byte addresses.
// Zero addresses deliberately remain unconfigured; firmware never assigns
// upper/lower roles from enumeration order.
static const uint8_t TM_DS18B20_UPPER_ROM[8] = {0, 0, 0, 0, 0, 0, 0, 0};
static const uint8_t TM_DS18B20_LOWER_ROM[8] = {0, 0, 0, 0, 0, 0, 0, 0};

// Pressure reconstruction is implemented in pressure_conversion.h. The fixed
// front-end includes 1 kΩ per channel, typical 70 Ω MUX RON, and a 12 kΩ /
// 10 kΩ common-output divider. Nominal gain is 2.307; calibrate each ADC path.
static const float TM_MUX_FULL_SCALE_VOLTS = 5.0f;
static const uint16_t TM_ADC_SAMPLES = 4;
static const uint16_t TM_MUX_SETTLE_US = 500;
static const uint32_t TM_DS18B20_CONVERSION_MS = 750;
static const uint32_t TM_DS18B20_STALE_MS = 3000;

// PC817 address stages use the documented emitter-follower topology:
// GPIO LOW lights the optocoupler LED and raises the MUX address input HIGH;
// GPIO HIGH turns it off and the 10 kOhm pull-down holds the input LOW.
// Therefore the firmware output level is inverted relative to the MUX bit.
static const bool TM_MUX_OPTO_INVERTED = true;

void sensorAcquisitionBegin();
void sensorAcquisitionScanStep();
void sensorAcquisitionCopy(SensorSnapshot &destination);
