// SPDX-License-Identifier: MIT
#pragma once

#include <algorithm>
#include <array>
#include <chrono>
#include <thread>

#include "ads1x15.hpp"
#include "i2c.hpp"
#include "joystick.hpp"
#include "stick_pair.hpp"

namespace pad {
// Split ESPP's blocking sample_mv into start/finish so both chips convert
// concurrently. ALERT is unused, so leave the comparator disabled.
class StickAdc : public espp::Ads1x15 {
  using Clock = std::chrono::steady_clock;
  Clock::time_point ready_{};

public:
  explicit StickAdc(const Ads1015Config &config) : Ads1x15(config) {}

  void start(unsigned axis, std::error_code &ec) {
    const uint16_t mux = axis ? 0x5000 : 0x4000; // AIN1 or AIN0 vs GND
    const uint16_t word = 0x8000 | mux | uint16_t(gain_) | 0x0100 |
                          uint16_t(ads1015rate_) | 0x0003;
    write_u16_to_register(uint8_t(Register::POINTER_CONFIG), word, ec);
    // 3300 SPS plus oscillator tolerance and wake-up. At 100 kHz the
    // other device normally occupies almost this entire interval.
    ready_ = Clock::now() + std::chrono::microseconds(400);
  }

  float finish_mv(std::error_code &ec) {
    while (Clock::now() < ready_) {}
    const auto raw = read_u16_from_register(uint8_t(Register::POINTER_CONVERT), ec);
    if (ec || (raw & 0x8000))
      return 0;
    return raw_to_mv(static_cast<int16_t>(raw >> 4));
  }
};

class Sticks {
public:
  using Sample = Axes;
  Sticks(StickAdc &left, StickAdc &right) : left_(left), right_(right) {}
  Sample read() { return scan_pair(left_, right_, center_); }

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
  StickAdc &left_, &right_;
  Sample center_{2048, 2048, 2048, 2048};
};
} // namespace pad
