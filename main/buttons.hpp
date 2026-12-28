// SPDX-License-Identifier: MIT
#pragma once

#include <array>
#include <atomic>
#include <cstdint>

namespace pad {
// Physical left P0..7 are Up, Left, Right, Down, L2, L1, click, Back.
// Normalize to clockwise D-pad order followed by bumper, trigger, click, Back.
constexpr uint8_t left_keys(uint8_t p) {
  return (p & 0xc1) | ((p & 0x0c) >> 1) | ((p & 0x02) << 2) |
         ((p & 0x10) << 1) | ((p & 0x20) >> 1);
}

// Both PCF8574 INT outputs share one active-low, open-drain line.
// Only notify() runs on the ESPP interrupt task. The input task owns the bus.
class Buttons {
public:
  using State = std::array<uint8_t, 2>;

  void notify() { pending_.store(true); }

  template <typename Bus> State update(Bus &bus, bool line_low) {
    const bool edge = pending_.exchange(false);
    // A pulse can be lost during a port read. Also resync every eight reports.
    if (edge || line_low || previous_ != stable_ || ++idle_ >= 8) {
      idle_ = 0;
      for (unsigned i = 0; i < 2; ++i) {
        uint8_t raw{};
        // Read both to acknowledge both sources. Never write zero to a switch pin.
        if (!bus.read(0x20 + i, &raw, 1)) {
          previous_[i] = stable_[i] = 0;
          continue;
        }
        const uint8_t sample = ~raw;
        const uint8_t changed = sample ^ previous_[i];
        stable_[i] = (stable_[i] & changed) | (sample & ~changed);
        previous_[i] = sample;
      }
    }
    return stable_;
  }

private:
  std::atomic<bool> pending_{true};
  State previous_{}, stable_{};
  unsigned idle_{};
};
} // namespace pad
