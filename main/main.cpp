// SPDX-License-Identifier: MIT
#include <chrono>
#include <thread>

#include "gamepad.hpp"
#include "inputs.hpp"
#include "logger.hpp"
#include "task.hpp"

using namespace std::chrono_literals;

extern "C" void app_main(void) {
  espp::Logger logger({.tag = "Tab5 Gamepad", .level = espp::Logger::Verbosity::INFO});
  espp::I2c bus({.sda_io_num = GPIO_NUM_5, .scl_io_num = GPIO_NUM_6, .clk_speed = 100000});
  pad::SwitchBank left_keys(bus, 0x20), right_keys(bus, 0x21);
  pad::Sticks sticks;
  logger.info("Calibrating sticks");
  sticks.calibrate();
  espp::Joystick left(sticks.config(0)), right(sticks.config(1));

  espp::UsbDevice usb(pad::usb_config());
  std::error_code ec;
  if (!usb.initialize(ec)) {
    logger.error("USB initialization failed: {}", ec.message());
    return;
  }

  pad::Report report;
  espp::Task task({
      .callback = [&](auto &mutex, auto &cv) -> bool {
        const auto next = std::chrono::steady_clock::now() + 4ms;
        const auto axes = sticks.read();
        left.update(axes[0], axes[1]);
        right.update(axes[2], axes[3]);
        report.set_left_joystick(left.x(), left.y());
        // A3 uses the same Grip PCB rotated 180 degrees on the right.
        report.set_right_joystick(-right.x(), -right.y());
        pad::set_keys(report, left_keys.read(), right_keys.read());
        if (usb.is_hid_ready()) {
          // ESPP stores the report ID and alignment padding before the wire payload.
          std::span<const uint8_t> data(report.data() + pad::Report::data_offset,
                                        pad::Report::num_data_bytes);
          usb.write_hid_report(pad::report_id, data);
        }
        std::unique_lock lock(mutex);
        cv.wait_until(lock, next);
        return false;
      },
      .task_config = {.name = "Gamepad", .stack_size_bytes = 6144},
  });
  if (!task.start()) {
    logger.error("Could not start input task");
    return;
  }
  logger.info("USB HID gamepad started");
  while (true)
    std::this_thread::sleep_for(1s);
}
