#include "../src/calibration_core.h"

#include <cassert>
#include <cmath>
#include <limits>

using tm_calibration::Channel;
using tm_calibration::Point;
using tm_calibration::Result;

static Channel linear() {
    Channel c = {};
    c.mode = 1;
    c.pointCount = 2;
    c.points[0] = Point{0.5f, 0.0f};
    c.points[1] = Point{4.5f, 4.0f};
    c.windowMin = 0.5f;
    c.windowMax = 4.5f;
    return c;
}

int main() {
    // All 32 logical pressure channels map station-major, upper then lower.
    for (uint8_t station = 1; station <= 16; ++station) {
        assert(tm_calibration::pressureChannelId(station, 1) == (station - 1) * 2 + 1);
        assert(tm_calibration::pressureChannelId(station, 2) == (station - 1) * 2 + 2);
    }
    assert(tm_calibration::pressureChannelId(0, 1) == 0);
    assert(tm_calibration::pressureChannelId(17, 1) == 0);
    assert(tm_calibration::pressureChannelId(1, 0) == 0);
    assert(tm_calibration::pressureChannelId(1, 3) == 0);
    assert(tm_calibration::sharedTemperatureChannelId(true) == 33);
    assert(tm_calibration::sharedTemperatureChannelId(false) == 34);

    // Legacy P1,T1,P2,T2 migration selects odd positions 1..63.
    for (uint8_t station = 1; station <= 16; ++station) {
        assert(tm_calibration::legacyPressureChannelId(station, 1) == (station - 1) * 4 + 1);
        assert(tm_calibration::legacyPressureChannelId(station, 2) == (station - 1) * 4 + 3);
    }
    assert(tm_calibration::legacyPressureChannelId(0, 1) == 0);
    assert(tm_calibration::legacyPressureChannelId(17, 2) == 0);

    Channel c = linear();
    assert(tm_calibration::validate(c) == tm_calibration::ValidationIssue::none);
    Channel malformed = c;
    malformed.pointCount = 1;
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::point_count);
    malformed = c;
    malformed.points[0].value = std::numeric_limits<float>::quiet_NaN();
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::not_finite);
    malformed = c;
    malformed.points[1].voltage = 5.1f;
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::voltage_range);
    malformed = c;
    malformed.points[1].voltage = malformed.points[0].voltage;
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::not_ascending);
    malformed = c;
    malformed.windowMax = malformed.windowMin;
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::window_invalid);
    malformed = c;
    malformed.mode = 3;
    assert(tm_calibration::validate(malformed) == tm_calibration::ValidationIssue::invalid_mode);
    assert(tm_calibration::isSane(c));
    float value = -99.0f;
    assert(tm_calibration::convert(c, 0.5f, value) == Result::valid);
    assert(std::fabs(value - 0.0f) < 1e-6f);
    assert(tm_calibration::convert(c, 2.5f, value) == Result::valid);
    assert(std::fabs(value - 2.0f) < 1e-6f);
    assert(tm_calibration::convert(c, 4.5f, value) == Result::valid);
    assert(std::fabs(value - 4.0f) < 1e-6f);
    assert(tm_calibration::convert(c, 0.25f, value) == Result::out_of_range);
    assert(tm_calibration::convert(c, 4.75f, value) == Result::out_of_range);
    assert(tm_calibration::convert(c, std::numeric_limits<float>::quiet_NaN(), value) == Result::out_of_range);

    // The valid window may be narrower than the point span; points outside
    // the window remain legal and the curve extrapolates within the window.
    c.windowMin = 1.0f;
    c.windowMax = 4.0f;
    assert(tm_calibration::isSane(c));
    assert(tm_calibration::convert(c, 1.0f, value) == Result::valid);
    assert(std::fabs(value - 0.5f) < 1e-6f);

    Channel nonlinear = {};
    nonlinear.mode = 2;
    nonlinear.pointCount = 5;
    nonlinear.windowMin = 0.0f;
    nonlinear.windowMax = 5.0f;
    for (uint8_t i = 0; i < 5; ++i)
        nonlinear.points[i] = Point{static_cast<float>(i), static_cast<float>(i * i)};
    assert(tm_calibration::isSane(nonlinear));
    assert(tm_calibration::convert(nonlinear, 2.5f, value) == Result::valid);
    assert(std::fabs(value - 6.5f) < 1e-6f); // segment between (2,4) and (3,9)

    Channel invalid = c;
    invalid.points[1].voltage = invalid.points[0].voltage;
    assert(!tm_calibration::isSane(invalid));
    invalid = c;
    invalid.windowMin = std::numeric_limits<float>::quiet_NaN();
    assert(!tm_calibration::isSane(invalid));
    invalid = c;
    invalid.points[0].value = std::numeric_limits<float>::infinity();
    assert(!tm_calibration::isSane(invalid));

    // Finite calibration knots can still overflow during interpolation;
    // conversion must reject a non-finite result rather than publish it.
    Channel overflow = linear();
    overflow.points[0].value = std::numeric_limits<float>::max();
    overflow.points[1].value = -std::numeric_limits<float>::max();
    assert(tm_calibration::convert(overflow, 2.5f, value) == Result::out_of_range);

    Channel empty = {};
    empty.windowMin = 0.0f;
    empty.windowMax = 5.0f;
    assert(tm_calibration::isSane(empty));
    assert(tm_calibration::convert(empty, 1.0f, value) == Result::unconfigured);
    return 0;
}
