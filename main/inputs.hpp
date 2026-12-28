// SPDX-License-Identifier: MIT
#pragma once

#include <algorithm>
#include <array>
#include <chrono>
#include <thread>

#include "ads1x15.hpp"
#include "i2c.hpp"
#include "joystick.hpp"
#include "oneshot_adc.hpp"

namespace pad {
class Sticks {
public:
  using Sample = std::array<float, 4>;

  explicit Sticks(espp::Ads1x15 &remote) : remote_(remote) {}

  Sample read(bool both = false) {
    Sample values{};
    for (size_t i = 0; i < channels_.size(); ++i) {
      for (int n = 0; n < 4; ++n)
        values[i] += adc_.read_raw(channels_[i]).value_or(center_[i]) * 0.25f;
    }
    // Alternate the single-shot conversions to leave time for both PCFs at 100 kHz.
    for (int i = 0; i < (both ? 2 : 1); ++i) {
      const auto axis = next_axis_;
      next_axis_ ^= 1;
      std::error_code ec;
      const float mv = remote_.sample_mv(axis, ec);
      if (ec) {
        right_ = {center_[2], center_[3]};
        break;
      }
      right_[axis] = std::clamp(mv, 0.0f, 3300.0f) * (4095.0f / 3300.0f);
    }
    values[2] = right_[0];
    values[3] = right_[1];
    return values;
  }

  void calibrate() {
    Sample average{};
    for (int i = 0; i < 32; ++i) {
      const auto values = read(true);
      for (size_t j = 0; j < average.size(); ++j)
        average[j] += values[j] / 32.0f;
      std::this_thread::sleep_for(std::chrono::milliseconds(2));
    }
    for (size_t j = 0; j < average.size(); ++j)
      if (average[j] > 1400 && average[j] < 2700)
        center_[j] = average[j];
  }

  espp::Joystick::Config config(size_t pair) const {
    return {.x_calibration = {.center = center_[pair * 2], .minimum = 0, .maximum = 4095},
            .y_calibration = {.center = center_[pair * 2 + 1], .minimum = 0, .maximum = 4095},
            .type = espp::Joystick::Type::CIRCULAR,
            .center_deadzone_radius = 0.07f,
            .range_deadzone = 0.05f};
  }

private:
  espp::Ads1x15 &remote_;
  std::array<float, 2> right_{2048, 2048};
  int next_axis_{0};
  Sample center_{2048, 2048, 2048, 2048};
  const std::vector<espp::AdcConfig> channels_{
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_0, .attenuation = ADC_ATTEN_DB_12},
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_1, .attenuation = ADC_ATTEN_DB_12},
  };
  espp::OneshotAdc adc_{{.unit = ADC_UNIT_1, .channels = channels_}};
};
} // namespace pad
