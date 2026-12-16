#include "sensor_acquisition.h"

#include <DallasTemperature.h>
#include <OneWire.h>
#include <freertos/FreeRTOS.h>
#include <freertos/portmacro.h>
#include <math.h>

static SensorSnapshot g_snapshot = {};
static portMUX_TYPE g_snapshotMux = portMUX_INITIALIZER_UNLOCKED;
static uint8_t g_nextStation = 0;

static OneWire g_oneWire(TM_DS18B20_DATA_GPIO);
static DallasTemperature g_temperatures(&g_oneWire);
static DeviceAddress g_upperRom = {};
static DeviceAddress g_lowerRom = {};
static bool g_temperatureConversionPending = false;
static uint32_t g_temperatureConversionStartedMs = 0;

static bool romConfigured(const uint8_t rom[8]) {
    for (uint8_t i = 0; i < 8; ++i) {
        if (rom[i] != 0) return true;
    }
    return false;
}

static void copyRom(DeviceAddress destination, const uint8_t source[8]) {
    for (uint8_t i = 0; i < 8; ++i) destination[i] = source[i];
}

static void logRom(const DeviceAddress address) {
    for (uint8_t i = 0; i < 8; ++i) {
        Serial.printf("%02X", address[i]);
        if (i != 7) Serial.print(":");
    }
}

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
    const float adcVolts = static_cast<float>(adcMilliVolts) / 1000.0f;
    float sensorVolts = adcVolts
        * (TM_MUX_FULL_SCALE_VOLTS / TM_ADC_FULL_SCALE_VOLTS);
    if (sensorVolts < 0.0f) sensorVolts = 0.0f;
    if (sensorVolts > TM_MUX_FULL_SCALE_VOLTS) sensorVolts = TM_MUX_FULL_SCALE_VOLTS;
    return sensorVolts;
}

static void discoverAndConfigureTemperatureSensors() {
    const int count = g_temperatures.getDeviceCount();
    Serial.printf("[sensors] DS18B20 devices found on GPIO%u: %d\n",
                  TM_DS18B20_DATA_GPIO, count);
    for (int index = 0; index < count; ++index) {
        DeviceAddress address;
        if (g_temperatures.getAddress(address, static_cast<uint8_t>(index))) {
            Serial.print("[sensors] DS18B20 ROM ");
            logRom(address);
            Serial.println();
        }
    }

    const bool upperConfigured = romConfigured(TM_DS18B20_UPPER_ROM);
    const bool lowerConfigured = romConfigured(TM_DS18B20_LOWER_ROM);
    if (upperConfigured) {
        copyRom(g_upperRom, TM_DS18B20_UPPER_ROM);
        if (!g_temperatures.validAddress(g_upperRom)) {
            Serial.println("[sensors] configured upper DS18B20 ROM is invalid");
        } else {
            g_temperatures.setResolution(g_upperRom, 12);
        }
    }
    if (lowerConfigured) {
        copyRom(g_lowerRom, TM_DS18B20_LOWER_ROM);
        if (!g_temperatures.validAddress(g_lowerRom)) {
            Serial.println("[sensors] configured lower DS18B20 ROM is invalid");
        } else {
            g_temperatures.setResolution(g_lowerRom, 12);
        }
    }

    portENTER_CRITICAL(&g_snapshotMux);
    g_snapshot.temperatureConfigured[0] =
        upperConfigured && g_temperatures.validAddress(g_upperRom);
    g_snapshot.temperatureConfigured[1] =
        lowerConfigured && g_temperatures.validAddress(g_lowerRom);
    portEXIT_CRITICAL(&g_snapshotMux);

    if (!upperConfigured || !lowerConfigured) {
        Serial.println("[sensors] upper/lower ROMs are not configured; readings stay null");
    }
}

static void serviceTemperatureConversion() {
    const uint32_t now = millis();
    if (g_temperatureConversionPending) {
        if (static_cast<uint32_t>(now - g_temperatureConversionStartedMs)
            < TM_DS18B20_CONVERSION_MS) {
            return;
        }

        float readings[TM_SHARED_TEMPERATURES] = {
            DEVICE_DISCONNECTED_C, DEVICE_DISCONNECTED_C
        };
        bool configured[TM_SHARED_TEMPERATURES] = {false, false};
        configured[0] = romConfigured(TM_DS18B20_UPPER_ROM)
            && g_temperatures.validAddress(g_upperRom);
        configured[1] = romConfigured(TM_DS18B20_LOWER_ROM)
            && g_temperatures.validAddress(g_lowerRom);

        if (configured[0]) readings[0] = g_temperatures.getTempC(g_upperRom);
        if (configured[1]) readings[1] = g_temperatures.getTempC(g_lowerRom);

        portENTER_CRITICAL(&g_snapshotMux);
        for (uint8_t side = 0; side < TM_SHARED_TEMPERATURES; ++side) {
            const bool valid = configured[side] && isfinite(readings[side])
                && readings[side] != DEVICE_DISCONNECTED_C
                && readings[side] >= -55.0f && readings[side] <= 125.0f;
            g_snapshot.temperatureConfigured[side] = configured[side];
            g_snapshot.temperatureValid[side] = valid;
            g_snapshot.temperatureC[side] = valid ? readings[side] : NAN;
            g_snapshot.temperatureSampleMs[side] = valid ? now : 0;
        }
        portEXIT_CRITICAL(&g_snapshotMux);
        g_temperatureConversionPending = false;
    }

    if (!g_temperatureConversionPending) {
        // Non-blocking conversion: loop() and the watchdog are never held for
        // the DS18B20's up-to-750 ms 12-bit conversion interval.
        g_temperatures.requestTemperatures();
        g_temperatureConversionStartedMs = now;
        g_temperatureConversionPending = true;
    }
}

void sensorAcquisitionBegin() {
    for (uint8_t bit = 0; bit < 4; ++bit) {
        pinMode(TM_MUX_ADDR_GPIO[bit], OUTPUT);
    }
    setMuxAddress(0);

    pinMode(TM_PRESSURE_MUX1_ADC_GPIO, INPUT);
    pinMode(TM_PRESSURE_MUX2_ADC_GPIO, INPUT);
    // GPIO27 is the PC817-isolated MUT3 common-output signal; R50 pulls it up to +3V3.
    pinMode(TM_STATION_STATUS_GPIO, INPUT);

    analogReadResolution(12);
    analogSetPinAttenuation(TM_PRESSURE_MUX1_ADC_GPIO, ADC_11db);
    analogSetPinAttenuation(TM_PRESSURE_MUX2_ADC_GPIO, ADC_11db);

    g_temperatures.begin();
    g_temperatures.setWaitForConversion(false);
    g_temperatures.setCheckForConversion(false);
    g_temperatures.setResolution(12);

    g_nextStation = 0;
    portENTER_CRITICAL(&g_snapshotMux);
    g_snapshot = {};
    portEXIT_CRITICAL(&g_snapshotMux);

    discoverAndConfigureTemperatureSensors();
    serviceTemperatureConversion();
}

void sensorAcquisitionScanStep() {
    serviceTemperatureConversion();

    const uint8_t station = g_nextStation;
    const uint8_t pressureAdc = tmPressureAdcGpioForStation(station);
    const uint8_t upperChannel = tmPressureMuxChannelForStation(station, 0U);
    const uint8_t lowerChannel = tmPressureMuxChannelForStation(station, 1U);

    // Select and read the upper sensor from the station's pressure MUX bank.
    setMuxAddress(upperChannel);
    delayMicroseconds(TM_MUX_SETTLE_US);
    const uint16_t upperMilliVolts = readAdcMilliVoltsAveraged(pressureAdc);

    // The same MUX bank stores lower pressure in the following channel.
    setMuxAddress(lowerChannel);
    delayMicroseconds(TM_MUX_SETTLE_US);
    const uint16_t lowerMilliVolts = readAdcMilliVoltsAveraged(pressureAdc);

    // The third MUX is indexed directly by station number, not by pressure
    // channel number. Active PLC input is LOW through the status optocoupler.
    setMuxAddress(tmStationStatusMuxChannel(station));
    delayMicroseconds(TM_MUX_SETTLE_US);
    const bool active = digitalRead(TM_STATION_STATUS_GPIO) == LOW;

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
