// SPDX-License-Identifier: MIT
#include <chrono>
#include <thread>

#include "buttons.hpp"
#include "gamepad.hpp"
#include "interrupt.hpp"
#include "inputs.hpp"
#include "logger.hpp"
#include "task.hpp"

using namespace std::chrono_literals;

extern "C" void app_main(void) {
  espp::Logger logger({.tag = "Tab5 Gamepad", .level = espp::Logger::Verbosity::INFO});
  espp::I2c bus({.sda_io_num = GPIO_NUM_5, .scl_io_num = GPIO_NUM_6, .clk_speed = 100000});
  pad::Buttons buttons;
  espp::Interrupt::PinConfig int_pin{
      .gpio_num = GPIO_NUM_4, // XIAO D3, pulled up by carrier R3
      .callback = [&](const espp::Interrupt::Event &) { buttons.notify(); },
      .active_level = espp::Interrupt::ActiveLevel::LOW,
      .interrupt_type = espp::Interrupt::Type::FALLING_EDGE,
  };
  espp::Interrupt interrupt({
      .interrupts = {int_pin},
      .task_config = {.name = "Button INT", .stack_size_bytes = 4096, .priority = 5},
  });
  std::error_code ec;
  auto attach = [&](uint8_t address) {
    return bus.add_device<uint8_t>(
        {.device_address = address,
         .timeout_ms = static_cast<int>(bus.config().timeout_ms),
         .scl_speed_hz = bus.config().clk_speed,
         .log_level = espp::Logger::Verbosity::WARN},
        ec);
  };
  const auto left_device = attach(0x48);
  if (!left_device) {
    logger.error("Left ADS1015 setup failed: {}", ec.message());
    return;
  }
  const auto right_device = attach(0x49);
  if (!right_device) {
    logger.error("Right ADS1015 setup failed: {}", ec.message());
    return;
  }
  auto adc_config = [](uint8_t address, const auto &device) {
    return espp::Ads1x15::Ads1015Config{
        .device_address = address,
        .write = espp::make_i2c_addressed_write(device),
        .read = espp::make_i2c_addressed_read(device),
        .gain = espp::Ads1x15::Gain::ONE,
        .sample_rate = espp::Ads1x15::Ads1015Rate::SPS3300,
    };
  };
  pad::StickAdc left_adc(adc_config(0x48, left_device));
  pad::StickAdc right_adc(adc_config(0x49, right_device));
  pad::Sticks sticks(left_adc, right_adc);
  logger.info("Calibrating sticks");
  sticks.calibrate();
  espp::Joystick left(sticks.config(0)), right(sticks.config(1));

  espp::UsbDevice usb(pad::usb_config());
  if (!usb.initialize(ec)) {
    logger.error("USB initialization failed: {}", ec.message());
    return;
  }

  pad::Report report;
  espp::Task task({
      .callback = [&](auto &mutex, auto &cv) -> bool {
        const auto next = std::chrono::steady_clock::now() + 4ms;
        const auto keys = buttons.update(bus, interrupt.is_active(int_pin));
        const auto axes = sticks.read();
        left.update(axes[0], axes[1]);
        right.update(axes[2], axes[3]);
        report.set_left_joystick(left.x(), left.y());
        // The right Grip is installed with the stick rotated 180 degrees.
        report.set_right_joystick(-right.x(), -right.y());
        pad::set_keys(report, pad::left_keys(keys[0]), keys[1]);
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
