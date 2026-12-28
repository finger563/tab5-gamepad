// SPDX-License-Identifier: MIT
#pragma once

#include "hid-rp-gamepad.hpp"
#include "usb_device.hpp"

namespace pad {
constexpr uint8_t report_id = 1;
using Report = espp::GamepadInputReport<10, uint16_t, uint16_t, 0, 65535, 0, 1023, report_id>;

inline espp::UsbDevice::Config usb_config() {
  using namespace hid::page;
  using namespace hid::rdf;
  constexpr auto bytes = descriptor(usage_page<generic_desktop>(), usage(generic_desktop::GAMEPAD),
                                    collection::application(Report::get_descriptor()));
  espp::UsbDevice::Config cfg;
  // Shared pid.codes private test pair only. Replace before distributing hardware.
  cfg.vid = 0x1209;
  cfg.pid = 0x0001;
  cfg.product = "Tab5 Gamepad A4";
  cfg.max_power_ma = 250;
  auto &function = cfg.hid.emplace();
  function.poll_interval_ms = 4;
  function.report_descriptor.assign(bytes.begin(), bytes.end());
  return cfg;
}

// Active-high, debounced samples ordered P0 through P7 on each PCF8574.
inline void set_keys(Report &report, uint8_t left, uint8_t right) {
  const bool up = left & 1, east = left & 2, down = left & 4, west = left & 8;
  report.set_hat(up && !down, down && !up, west && !east, east && !west);
  for (int i = 0; i < 4; ++i)
    report.set_button(i + 1, right & (1 << i)); // A B X Y
  for (int side = 0; side < 2; ++side) {
    const auto keys = side ? right : left;
    report.set_button(5 + side, keys & 0x10); // bumpers
    report.set_button(7 + side, keys & 0x80); // back, start
    report.set_button(9 + side, keys & 0x40); // stick clicks
  }
  report.set_left_trigger(left & 0x20 ? 1.0f : 0.0f);
  report.set_right_trigger(right & 0x20 ? 1.0f : 0.0f);
}
} // namespace pad
