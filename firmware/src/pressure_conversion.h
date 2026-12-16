#pragma once

#include <stdint.h>

namespace tm_pressure {

// Fixed ProtoFlow path: 1 kOhm per-channel series resistor + CD74HC4067
// switch + 12 kOhm upper / 10 kOhm lower common-output divider.
// 70 ohm is the TI CD74HC4067 typical RON reference at VCC=4.5 V.
// Measure the real module and calibrate each assembled board.
constexpr float kChannelSeriesOhms = 1000.0f;
constexpr float kMuxRonTypicalOhms = 70.0f;
constexpr float kDividerTopOhms = 12000.0f;
constexpr float kDividerBottomOhms = 10000.0f;
constexpr float kPressureReconstructionGain =
    (kChannelSeriesOhms + kMuxRonTypicalOhms
     + kDividerTopOhms + kDividerBottomOhms) / kDividerBottomOhms;
constexpr float kMuxFullScaleVolts = 5.0f;

inline float reconstructSensorVoltage(uint16_t adcMilliVolts) {
    float sensorVolts =
        (static_cast<float>(adcMilliVolts) / 1000.0f)
        * kPressureReconstructionGain;
    if (sensorVolts < 0.0f) sensorVolts = 0.0f;
    if (sensorVolts > kMuxFullScaleVolts) sensorVolts = kMuxFullScaleVolts;
    return sensorVolts;
}

}  // namespace tm_pressure
