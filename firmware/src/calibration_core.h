#pragma once

// Portable calibration primitives shared by the ESP32 firmware and native tests.
// This header deliberately has no Arduino/ESP-IDF dependencies.
#include <cmath>
#include <cstdint>

namespace tm_calibration {

static const uint8_t kStationCount = 16;
static const uint8_t kNozzlesPerStation = 2;
static const uint8_t kPressureChannelCount = 32;
static const uint8_t kChannelCount = 34;
static const uint8_t kLegacyChannelCount = 64;
static const float kVoltageMin = 0.0f;
static const float kVoltageMax = 5.0f;

struct Point {
    float voltage;
    float value;
};

struct Channel {
    uint8_t mode;
    uint8_t pointCount;
    Point points[5];
    float windowMin;
    float windowMax;
};

enum class Result : uint8_t { valid, unconfigured, out_of_range };

enum class ValidationIssue : uint8_t {
    none, invalid_mode, point_count, not_finite, voltage_range,
    not_ascending, window_invalid
};

inline ValidationIssue validate(const Channel &c) {
    if (c.mode > 2) return ValidationIssue::invalid_mode;
    const uint8_t expected = c.mode == 0 ? 0 : (c.mode == 1 ? 2 : 5);
    if (c.pointCount != expected) return ValidationIssue::point_count;
    for (uint8_t i = 0; i < expected; ++i) {
        const Point &p = c.points[i];
        if (!std::isfinite(p.voltage) || !std::isfinite(p.value))
            return ValidationIssue::not_finite;
        if (p.voltage < kVoltageMin || p.voltage > kVoltageMax)
            return ValidationIssue::voltage_range;
        if (i && p.voltage <= c.points[i - 1].voltage)
            return ValidationIssue::not_ascending;
    }
    if (!std::isfinite(c.windowMin) || !std::isfinite(c.windowMax) ||
        c.windowMin < kVoltageMin || c.windowMax > kVoltageMax ||
        c.windowMin >= c.windowMax) return ValidationIssue::window_invalid;
    return ValidationIssue::none;
}

inline uint8_t pressureChannelId(uint8_t stationId, uint8_t nozzleId) {
    if (stationId < 1 || stationId > kStationCount ||
        nozzleId < 1 || nozzleId > kNozzlesPerStation) return 0;
    return static_cast<uint8_t>((stationId - 1) * kNozzlesPerStation + nozzleId);
}

inline uint8_t sharedTemperatureChannelId(bool upper) {
    return static_cast<uint8_t>(kPressureChannelCount + (upper ? 1 : 2));
}

inline uint8_t legacyPressureChannelId(uint8_t stationId, uint8_t nozzleId) {
    if (stationId < 1 || stationId > kStationCount ||
        nozzleId < 1 || nozzleId > kNozzlesPerStation) return 0;
    return static_cast<uint8_t>((stationId - 1) * 4 + (nozzleId - 1) * 2 + 1);
}

inline bool isSane(const Channel &calibration) {
    if (calibration.mode > 2) return false;
    const uint8_t expected = calibration.mode == 0 ? 0 :
                             (calibration.mode == 1 ? 2 : 5);
    if (calibration.pointCount != expected) return false;
    if (!std::isfinite(calibration.windowMin) ||
        !std::isfinite(calibration.windowMax) ||
        calibration.windowMin < kVoltageMin ||
        calibration.windowMax > kVoltageMax ||
        calibration.windowMin >= calibration.windowMax) return false;
    for (uint8_t i = 0; i < expected; ++i) {
        const Point &p = calibration.points[i];
        if (!std::isfinite(p.voltage) || !std::isfinite(p.value) ||
            p.voltage < kVoltageMin || p.voltage > kVoltageMax) return false;
        if (i && p.voltage <= calibration.points[i - 1].voltage) return false;
    }
    return true;
}

// Same piecewise-linear interpolation and end-segment extrapolation as the
// browser preview and previous firmware implementation. The valid window is
// checked separately; calibration points need not lie inside that window.
inline Result convert(const Channel &calibration, float voltage, float &value) {
    if (calibration.mode == 0 || calibration.pointCount < 2)
        return Result::unconfigured;
    if (!std::isfinite(voltage) || voltage < calibration.windowMin ||
        voltage > calibration.windowMax) return Result::out_of_range;

    uint8_t segment = 0;
    while (segment + 1 < calibration.pointCount - 1 &&
           voltage > calibration.points[segment + 1].voltage) ++segment;
    const Point &left = calibration.points[segment];
    const Point &right = calibration.points[segment + 1];
    const float span = right.voltage - left.voltage;
    if (!std::isfinite(span) || span <= 0.0f) return Result::unconfigured;
    const float fraction = (voltage - left.voltage) / span;
    value = left.value + fraction * (right.value - left.value);
    return std::isfinite(value) ? Result::valid : Result::out_of_range;
}

} // namespace tm_calibration
