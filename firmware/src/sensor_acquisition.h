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
    bool stationStatusSampled[TM_SENSOR_STATIONS];
    uint32_t stationSampleMs[TM_SENSOR_STATIONS];

    float temperatureC[TM_SHARED_TEMPERATURES];
    bool temperatureConfigured[TM_SHARED_TEMPERATURES];
    bool temperatureValid[TM_SHARED_TEMPERATURES];
    uint32_t temperatureSampleMs[TM_SHARED_TEMPERATURES];

    uint32_t scanCount;
};

// Proposed ESP32 DevKit V1 pin map. GPIO25 is reserved here for the shared
// three-wire OneWire bus; verify this against the final wiring before power-on.
static const uint8_t TM_MUX_ADDR_GPIO[4] = {16, 17, 18, 19};
static const uint8_t TM_PRESSURE_MUX1_ADC_GPIO = 34;
static const uint8_t TM_PRESSURE_MUX2_ADC_GPIO = 35;
static const uint8_t TM_STATION_STATUS_GPIO = 27;
static const uint8_t TM_DS18B20_DATA_GPIO = 25;

// DS18B20 ROMs must be filled with the two discovered 8-byte addresses.
// Zero addresses deliberately remain unconfigured; firmware never assigns
// upper/lower roles from enumeration order.
static const uint8_t TM_DS18B20_UPPER_ROM[8] = {0, 0, 0, 0, 0, 0, 0, 0};
static const uint8_t TM_DS18B20_LOWER_ROM[8] = {0, 0, 0, 0, 0, 0, 0, 0};

// Provisional analog reconstruction only. The current PCB uses adjustable MT1/MT2
// common-output dividers; their actual transfer ratios must be measured and recorded
// before pressure calibration or production use. These nominal constants are not
// evidence that the trimmers are set to a 5.0 V -> 3.3 V ratio.
static const float TM_ADC_FULL_SCALE_VOLTS = 3.3f;
static const float TM_MUX_FULL_SCALE_VOLTS = 5.0f;
static const uint16_t TM_ADC_SAMPLES = 4;
static const uint16_t TM_MUX_SETTLE_US = 500;
static const uint32_t TM_DS18B20_CONVERSION_MS = 750;
static const uint32_t TM_DS18B20_STALE_MS = 3000;

// Current imported PCB polarity audit: O20/O21/O23 are GPIO-to-anode,
// cathode-to-GND, so those three address stages are active-HIGH. O22's LED
// is reversed (anode at GND, cathode driven through R3 by GPIO18) and cannot
// conduct. Keep S2 low; channels whose address requires S2=1 are not sampled.
// This is a firmware safety accommodation, not a hardware repair.
static const uint8_t TM_MUX_ADDR_ACTIVE_HIGH_MASK = 0x0BU; // S0, S1, S3
static const uint8_t TM_MUX_ADDR_DISABLED_MASK = 0x04U;    // S2 / O22
static const uint16_t TM_ADC_DISCARD_SAMPLES = 1U;
static constexpr bool tmMuxAddressChannelReachable(uint8_t channel) {
    return (channel & TM_MUX_ADDR_DISABLED_MASK) == 0U;
}

// The current PCB routes the two pressure banks as alternating upper/lower inputs:
// MUT1 M1..M16 = ST1..ST8 (upper, lower per station);
// MUT2 M17..M32 = ST9..ST16 (upper, lower per station).
// MUT3 DIN1..DIN16 remains one status channel per station. All three MUXes share
// S0..S3, so pressure channels require two address selections per station.
static constexpr uint8_t tmPressureMuxBankForStation(uint8_t station) {
    return station < 8U ? 0U : 1U;
}
static constexpr uint8_t tmPressureMuxChannelForStation(uint8_t station, uint8_t nozzle) {
    return static_cast<uint8_t>(((station % 8U) * 2U) + (nozzle == 0U ? 0U : 1U));
}
static constexpr uint8_t tmPressureAdcGpioForStation(uint8_t station) {
    return station < 8U ? TM_PRESSURE_MUX1_ADC_GPIO : TM_PRESSURE_MUX2_ADC_GPIO;
}
static constexpr uint8_t tmStationStatusMuxChannel(uint8_t station) {
    return station;
}

static_assert(tmPressureMuxBankForStation(0) == 0U, "ST1 must use MUT1");
static_assert(tmPressureMuxChannelForStation(0, 0) == 0U, "ST1 upper must use MUT1 CH0");
static_assert(tmPressureMuxChannelForStation(0, 1) == 1U, "ST1 lower must use MUT1 CH1");
static_assert(tmPressureMuxChannelForStation(1, 0) == 2U, "ST2 upper must use MUT1 CH2");
static_assert(tmPressureMuxChannelForStation(1, 1) == 3U, "ST2 lower must use MUT1 CH3");
static_assert(tmPressureMuxBankForStation(8) == 1U, "ST9 must use MUT2");
static_assert(tmPressureMuxChannelForStation(8, 0) == 0U, "ST9 upper must use MUT2 CH0");
static_assert(tmPressureMuxChannelForStation(15, 1) == 15U, "ST16 lower must use MUT2 CH15");
static_assert(tmStationStatusMuxChannel(15) == 15U, "ST16 status must use MUT3 CH15");
static_assert(tmMuxAddressChannelReachable(0U), "MUX channel 0 must remain reachable");
static_assert(tmMuxAddressChannelReachable(3U), "MUX channel 3 must remain reachable");
static_assert(tmMuxAddressChannelReachable(8U), "MUX channel 8 must remain reachable");
static_assert(!tmMuxAddressChannelReachable(4U), "O22 fault must block address bit S2");
static_assert(!tmMuxAddressChannelReachable(12U), "MUX channel 12 requires the blocked S2 bit");
static_assert(!tmMuxAddressChannelReachable(15U), "MUX channel 15 requires the blocked S2 bit");

void sensorAcquisitionBegin();
void sensorAcquisitionScanStep();
void sensorAcquisitionCopy(SensorSnapshot &destination);
