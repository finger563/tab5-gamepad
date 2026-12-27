// SPDX-License-Identifier: MIT
#pragma once

#include <array>
#include <chrono>
#include <thread>

#include "i2c.hpp"
#include "joystick.hpp"
#include "oneshot_adc.hpp"

namespace pad {
// Quasi-bidirectional pins power up released. Never drive a switch line low.
class SwitchBank {
public:
  SwitchBank(espp::I2c &bus, uint8_t address) : bus_(bus), address_(address) {}

  uint8_t read() {
    uint8_t raw{};
    if (!bus_.read(address_, &raw, 1)) {
      previous_ = stable_ = 0;
      return 0;
    }
    // Accept each bit after two matching samples, including releases.
    const uint8_t sample = ~raw;
    const uint8_t changed = sample ^ previous_;
    stable_ = (stable_ & changed) | (sample & ~changed);
    previous_ = sample;
    return stable_;
  }

private:
  espp::I2c &bus_;
  uint8_t address_;
  uint8_t previous_{}, stable_{};
};

class Sticks {
public:
  using Sample = std::array<float, 4>;

  Sample read() {
    Sample values{};
    for (size_t i = 0; i < channels_.size(); ++i) {
      for (int n = 0; n < 4; ++n)
        values[i] += adc_.read_raw(channels_[i]).value_or(center_[i]) * 0.25f;
    }
    return values;
  }

  void calibrate() {
    Sample average{};
    for (int i = 0; i < 32; ++i) {
      const auto values = read();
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
  Sample center_{2048, 2048, 2048, 2048};
  const std::vector<espp::AdcConfig> channels_{
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_0, .attenuation = ADC_ATTEN_DB_12},
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_1, .attenuation = ADC_ATTEN_DB_12},
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_3, .attenuation = ADC_ATTEN_DB_12},
      {.unit = ADC_UNIT_1, .channel = ADC_CHANNEL_6, .attenuation = ADC_ATTEN_DB_12}};
  espp::OneshotAdc adc_{{.unit = ADC_UNIT_1, .channels = channels_}};
};
} // namespace pad
