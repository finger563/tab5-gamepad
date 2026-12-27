# Tab5 Gamepad

[![Build and package](https://github.com/finger563/tab5-gamepad/actions/workflows/package_main.yml/badge.svg)](https://github.com/finger563/tab5-gamepad/actions/workflows/package_main.yml)

A landscape USB HID controller for the M5Stack Tab5. Two fixed grips flank an open battery bay. The Tab5 runs the game and powers the XIAO ESP32-S3 through the same short USB cable that carries input reports. No second battery or Bluetooth pairing.

![Assembled controller](renders/assembled.png)

**A1 engineering prototype.** The board is routed and the enclosure is printable. Nothing has been fabricated or tested on a Tab5 yet. Check the control footprints, USB elbow, cable bends, rail clearances, port access and host power budget before ordering parts. The display shows a Blender mockup. The device firmware runs on the controller.

| Start here | Contents |
| --- | --- |
| [Build notes](ASSEMBLY.md) | BOM, mounting envelopes, wiring and bench sequence |
| [Blender](mechanical/Tab5.blend) · [generator](mechanical/build.py) | Assembly, separate collections, materials, studio and cameras |
| [Six STL files](mechanical/print) | Two shells, two decks and two retention channels in mm |
| [KiCad project](electrical/Tab5.kicad_pro) · [schematic](electrical/Tab5.kicad_sch) · [PCB](electrical/Tab5.kicad_pcb) | Two-layer carrier, local symbols and footprints |
| [Firmware](main) · [dependencies](main/idf_component.yml) | ESP-IDF 6.1, ESPP, USB HID device |
| [Front](renders/front.png) · [Rear](renders/rear.png) · [Exploded](renders/exploded.png) | Full resolution views |

![Assembly breakdown](renders/exploded.png)

## Firmware

Built from [esp-cpp/template at 8f72d4b](https://github.com/esp-cpp/template/tree/8f72d4bd66831e8170d9c480a8fa85e6bed66ac4). The repository root is the ESP-IDF project. The template supplies the CMake layout, pre-commit formatting, issue and PR forms, size comparisons, static analysis and packaged programmer workflow. Static analysis runs on the PR event with console output. Hardware-only pushes skip firmware packaging.

From an activated ESP-IDF v6.1 shell, connect the XIAO directly to the development machine. Disconnect it from the Tab5 first.

```sh
idf.py set-target esp32s3
idf.py build
idf.py -p PORT flash
```

Substitute the XIAO port for PORT. The application takes the native USB PHY for HID. To reflash if the serial port disappears, hold BOOT while resetting the XIAO, release BOOT and select the bootloader port. UART logging uses the default console. Leave both sticks centered during power-up.

* [inputs.hpp](main/inputs.hpp) reads two PCF8574 banks over espp::I2c and takes four samples per axis with espp::OneshotAdc. espp::Joystick applies measured centers and a circular dead zone. Two consecutive equal readings debounce each switch independently.
* [gamepad.hpp](main/gamepad.hpp) uses espp::GamepadInputReport for the descriptor and payload, with report ID 1. D-pad opposites cancel. Buttons 1–10 are A, B, X, Y, L1, R1, Back, Start, L3, R3. L2 and R2 send full-scale or zero. The physical triggers are digital.
* [main.cpp](main/main.cpp) starts espp::UsbDevice, runs a nominal 4 ms espp::Task and logs startup with espp::Logger. Actual cadence depends on I²C timing, scheduling and host polling.
* On the Tab5, initialize the [ESPP board support](https://github.com/esp-cpp/espp/tree/v1.6.0/components/m5stack-tab5), call initialize_io_expanders() once and set_usb_a_power(true), then start [espp::UsbHost](https://github.com/esp-cpp/espp/tree/v1.6.0/components/usb_host/example). See the [host callback example](host/README.md). A host application must consume the reports.

**Private testing only** for the shared [1209:0001 USB test ID](https://pid.codes/1209/0001/). Obtain and configure your own allocated pair before distributing or manufacturing devices.

## Rebuild and verify

Use a fresh checkout or commit edits first. Both generators overwrite their outputs. The KiCad generator uses KiCad 10's bundled Python with pcbnew. Its custom router is specific to this layout. Check any changed layout in the editor.

```sh
blender --background --python-exit-code 1 --python mechanical/build.py
python mechanical/check.py
python electrical/build.py
kicad-cli sch erc --exit-code-violations electrical/Tab5.kicad_sch
kicad-cli pcb drc --schematic-parity --exit-code-violations electrical/Tab5.kicad_pcb
```

Blender 5.3 and KiCad 10 were used for A1. Each exported mesh passed a welded-edge and connected-component check. KiCad returned zero ERC, DRC, unconnected pad and schematic parity findings. The custom symbols use passive pins and the footprints lack courtyards. The checks cannot validate pin functions, body interference or cable fit.

## Design references and license

The [M5Stack specifications](https://docs.m5stack.com/en/core/Tab5) and [official body mesh](https://github.com/m5stack/M5_Hardware/tree/master/Products/C145_Tab5/Structures) informed the clearances. The tablet, battery, switches and electronic parts in Blender are simplified reference geometries. This is an independent project.

Copyright © 2026 finger563. Hardware design, assembly, renders and documentation are licensed under [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt), without warranty. Software, generator scripts and template-derived files use the [MIT license](LICENSES/MIT.txt). The template retains its esp-cpp copyright. Dependencies remain under their respective licenses.
