# Tab5 host integration

For an existing Tab5 ESP-IDF application with espp/m5stack-tab5, espp/usb_host and espp/hid-rp 1.6.x, adapt the following within the application's long-lived main function. Include m5stack-tab5.hpp, usb_host.hpp and hid-rp-gamepad.hpp. Skip the expander initialization if already done. If your app owns the USB host, install only the device callback. The test VID/PID is shared, so also check the product string and report length.

```cpp
using Input = espp::GamepadInputReport<10>;
auto &board = espp::M5StackTab5::get();
if (!board.initialize_io_expanders() || !board.set_usb_a_power(true))
  return;

espp::UsbHost host({
    .on_device_connected = [](const std::shared_ptr<espp::UsbHost::HidDevice> &device) {
      const auto info = device->info();
      if (info.vid != 0x1209 || info.pid != 0x0001 || info.product != "Tab5 Gamepad A1")
        return;
      device->set_input_callback([](std::span<const uint8_t> bytes) {
        if (bytes.size() != Input::num_data_bytes + 1 || bytes[0] != 1)
          return;
        Input report;
        report.set_data(std::vector<uint8_t>(bytes.begin() + 1, bytes.end()));
        float x, y;
        report.get_left_joystick(x, y);
        const auto a = report.get_button(1);
        // Queue x, y, a and other decoded values for your game task.
        (void)a;
      });
    },
    .on_device_disconnected = [](const auto &) {
      // Reset cached state, including held buttons, here.
    },
});
std::error_code ec;
if (!host.initialize(ec))
  return;
// Keep host alive for the lifetime of your game loop.
```

The callback expects a raw USB report including its leading ID. Check the first frame on your host before integrating. Keep slow display updates outside the USB callback. This integration sketch is separate from the S3 build and has not been compiled on the P4.
