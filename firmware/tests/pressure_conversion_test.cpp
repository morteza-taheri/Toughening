#include "../src/pressure_conversion.h"

#include <cassert>
#include <cmath>
#include <initializer_list>

static bool near(float a, float b, float tolerance = 0.01f) {
    return std::fabs(a - b) <= tolerance;
}

int main() {
    using namespace tm_pressure;
    assert(near(kPressureReconstructionGain, 2.307f, 0.00001f));
    for (float sensorVolts : {0.5f, 0.7f, 1.2f, 2.5f, 4.5f}) {
        const float adcVolts = sensorVolts / kPressureReconstructionGain;
        const auto adcMilliVolts = static_cast<uint16_t>(std::lround(adcVolts * 1000.0f));
        assert(near(reconstructSensorVoltage(adcMilliVolts), sensorVolts, 0.006f));
    }
    const float ratio = 1.0f / kPressureReconstructionGain;
    const float adcAtFault = 5.25f * ratio;
    assert(adcAtFault < 2.45f && adcAtFault > 2.25f);
    const float adcStepForPointOneBar = 0.1f * ratio;
    assert(adcStepForPointOneBar > 0.042f && adcStepForPointOneBar < 0.045f);
    assert(near(reconstructSensorVoltage(5000), 5.0f, 0.001f));
    return 0;
}
