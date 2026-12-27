// SPDX-License-Identifier: MIT
#include <algorithm>
#include <array>
#include <cstdlib>
#include "driver/i2c_master.h"
#include "esp_adc/adc_oneshot.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "usb_device.hpp"

namespace {
using Report = std::array<uint8_t, 6>;
constexpr std::array channels{ADC_CHANNEL_0, ADC_CHANNEL_1, ADC_CHANNEL_3, ADC_CHANNEL_6};

i2c_master_dev_handle_t attach(i2c_master_bus_handle_t bus, uint8_t address) {
  i2c_device_config_t cfg{};
  cfg.dev_addr_length = I2C_ADDR_BIT_LEN_7;
  cfg.device_address = address;
  cfg.scl_speed_hz = 100000;
  i2c_master_dev_handle_t port{};
  ESP_ERROR_CHECK(i2c_master_bus_add_device(bus, &cfg, &port));
  // PCF8574 powers up with all quasi-bidirectional ports released.
  return port;
}

struct Bank {
  i2c_master_dev_handle_t port;
  uint8_t stable{}, previous{};
  uint8_t read() {
    uint8_t raw{};
    if (i2c_master_receive(port, &raw, 1, 10) != ESP_OK)
      return stable = previous = 0;
    const uint8_t sample = ~raw;
    const uint8_t changed = sample ^ previous;
    stable = (stable & changed) | (sample & ~changed);
    previous = sample;
    return stable;
  }
};

int sample(adc_oneshot_unit_handle_t adc, adc_channel_t channel) {
  int sum = 0;
  for (int j = 0; j < 4; ++j) {
    int value{};
    ESP_ERROR_CHECK(adc_oneshot_read(adc, channel, &value));
    sum += value;
  }
  return sum / 4;
}

uint8_t scale(int raw, int center) {
  int delta = raw - center;
  if (std::abs(delta) <= 120) return 0;
  const int range = std::max(1, (delta < 0 ? center : 4095 - center) - 120);
  int magnitude = std::min(127, (std::abs(delta) - 120) * 127 / range);
  return static_cast<uint8_t>(delta < 0 ? -magnitude : magnitude);
}
} // namespace

extern "C" void app_main() {
  i2c_master_bus_config_t bus_cfg{};
  bus_cfg.i2c_port = I2C_NUM_0;
  bus_cfg.sda_io_num = GPIO_NUM_5;
  bus_cfg.scl_io_num = GPIO_NUM_6;
  bus_cfg.clk_source = I2C_CLK_SRC_DEFAULT;
  bus_cfg.glitch_ignore_cnt = 7;
  i2c_master_bus_handle_t bus{};
  ESP_ERROR_CHECK(i2c_new_master_bus(&bus_cfg, &bus));
  Bank left{attach(bus, 0x20)}, right{attach(bus, 0x21)};

  adc_oneshot_unit_init_cfg_t unit{};
  unit.unit_id = ADC_UNIT_1;
  adc_oneshot_unit_handle_t adc{};
  ESP_ERROR_CHECK(adc_oneshot_new_unit(&unit, &adc));
  adc_oneshot_chan_cfg_t cc{};
  cc.atten = ADC_ATTEN_DB_12;
  cc.bitwidth = ADC_BITWIDTH_12;
  std::array<int,4> center{};
  for (auto ch : channels) ESP_ERROR_CHECK(adc_oneshot_config_channel(adc, ch, &cc));
  for (int j = 0; j < 32; ++j) {
    for (size_t i = 0; i < channels.size(); ++i)
      center[i] += sample(adc, channels[i]);
    vTaskDelay(pdMS_TO_TICKS(2));
  }
  for (auto &v : center) v = std::clamp(v / 32, 1400, 2700);

  espp::UsbDevice::Config cfg;
  // Shared pid.codes private test pair ONLY. Replace before distributing hardware.
  cfg.vid = 0x1209;
  cfg.pid = 0x0001;
  cfg.product = "Tab5 Gamepad A1";
  cfg.max_power_ma = 250;
  auto &hid = cfg.hid.emplace();
  hid.poll_interval_ms = 4;
  hid.report_descriptor = {
    0x05,1, 0x09,5, 0xa1,1, // Generic Desktop, Game Pad, Application
    0x05,9, 0x19,1, 0x29,16, 0x15,0, 0x25,1, 0x75,1, 0x95,16, 0x81,2,
    0x05,1, 0x09,0x30, 0x09,0x31, 0x09,0x33, 0x09,0x34,
    0x15,0x81, 0x25,127, 0x75,8, 0x95,4, 0x81,2, 0xc0
  };
  espp::UsbDevice usb(cfg);
  std::error_code ec;
  if (!usb.initialize(ec)) std::abort();
  while (true) {
    Report report{left.read(), right.read()};
    for (size_t i = 0; i < channels.size(); ++i)
      report[i + 2] = scale(sample(adc, channels[i]), center[i]);
    usb.write_hid_report(0, report);
    vTaskDelay(pdMS_TO_TICKS(4));
  }
}
