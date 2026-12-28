# Tab5 Gamepad

**A6 · Integrated Grip PCBs** — Each 1.2 mm board carries a PCF8574DWR, ADS1015IDGSR and four 0805 parts. Both Grips use the same PCB. Keep the A5.5 enclosure, A5.2 carrier, A3 shoulders, cables and ESPP firmware. Print the updated Grip gauge for a fit test.

**Building with socketed Adafruit modules?** Use the [A5.5 release](https://github.com/finger563/tab5-gamepad/releases/tag/A5.5) and its [complete manufacturing and video archive](https://github.com/finger563/tab5-gamepad/releases/download/A5.5/Tab5-A5.5.zip). The live site tracks A6.

[**Manufacturing and interactive assembly guide**](https://finger563.github.io/tab5-gamepad/) · [Shopping list](BOM.md) · [Hardware builds](https://github.com/finger563/tab5-gamepad/actions/workflows/hardware.yml)

[![Build and package](https://github.com/finger563/tab5-gamepad/actions/workflows/package_main.yml/badge.svg)](https://github.com/finger563/tab5-gamepad/actions/workflows/package_main.yml)

A landscape USB HID controller for the M5Stack Tab5. Two fixed grips flank an open battery bay. The Tab5 runs the game and powers the XIAO ESP32-S3 through the same short USB cable that carries input reports. No second battery or Bluetooth pairing.

![Assembled controller](renders/assembled.png)

**Watch the build** · [Full assembly](https://finger563.github.io/tab5-gamepad/assembly.mp4) · [Docking the Tab5](https://finger563.github.io/tab5-gamepad/docking.mp4) · [Editable Blender projects and chapters](https://finger563.github.io/tab5-gamepad/#videos)

The videos start with populated boards and an installed battery. Harness routing and cable motion are schematic. See the [animation source and rendering notes](mechanical/ANIMATION.md).

**[Quick-print fit kit](https://finger563.github.io/tab5-gamepad/quick.zip)** · [Print instructions](mechanical/quick/PRINT.md) · Ten pieces including fixed sticks, dummy controls and working rail latches.

**A5.5 tool-free docking** · Slide North onto both fixed dovetails until both recessed buttons pop up. Press both to remove the rail. The screws stay in the grips. Use the A5.4 tubs, A5.5 decks and North, two dovetails, two buttons and two [stainless springs](BOM.md#spring-and-capacitor-sourcing). Try [one latch first](https://finger563.github.io/tab5-gamepad/latch-fit.zip) and check the [spring calculations](https://finger563.github.io/tab5-gamepad/latches.csv). Start with the two faceplates to check thumb reach.

**A6 engineering prototype.** The [shopping list](BOM.md) covers two Adafruit 5628 sticks, fourteen B3F-1000 switches, five PCBs, twelve rear surface-mount components, four removable harnesses and enclosure hardware. Nothing has been fabricated or tested on a Tab5 yet. Check the control footprints, USB adapters, cable bends, rail clearances, port access and host power budget before ordering parts. The display shows a Blender mockup. The device firmware runs on the controller.

![Rear view with the battery in the side bay](renders/rear.png)

**A5.4 screwless Grip PCBs** — Six printed pins per deck locate the existing 1.2 mm PCBs. Nine ledges in each tub support the control loads. The assembled controller uses 11 screws, eight for the enclosure and three for the carrier. [Flex maps](https://finger563.github.io/tab5-gamepad/flex.svg) and [load cases](https://finger563.github.io/tab5-gamepad/flex.csv) show why a gap under a board matters. Check the [fit instructions](mechanical/gauges/FIT.md) before assembly.

**Shoulder retention** — Both switch boards slide into the tubs from above. The faceplates trap the ends when you close the grips. Leave the A3 Shoulder mounting holes empty. Print both A5.5 decks and both A5.4 tubs as a set. The [small shoulder kit](https://finger563.github.io/tab5-gamepad/shoulder-fit.zip) lets you try the guides and tabs before committing to full shells. [Fit instructions](mechanical/gauges/FIT.md)

**A6 wiring** — Build two copies of the same Grip PCB. Each has an onboard PCF8574 and ADS1015, local stick traces and its own shoulder plug. Bridge JP1 pins 1–2 on the left (0x20 / 0x48) and 2–3 on the right (0x21 / 0x49). Rotate the right board 180°. The 38.1 × 30.48 mm XIAO carrier feeds each J1 through five wires carrying 3.3 V, SCL, SDA, ground and shared active-low INT. Use the A5.2 carrier and A5.4 left tub with three M2 × 4 screws. Keep the A5 firmware and A5.1 South rail. Stock JST PH leads replace hand crimps. Only the three 6-inch shoulder jumpers need cutting. [Harness gauges](https://finger563.github.io/tab5-gamepad/gauges.zip) let you try the wiring in the production enclosure before ordering PCBs. See the [fit procedure](mechanical/gauges/FIT.md) and [measured paths](https://finger563.github.io/tab5-gamepad/harness.csv) before cutting leads. See the [hardware review](HARDWARE_REVIEW.md) for clearance estimates and test priorities.

| Start here | Contents |
| --- | --- |
| [Order parts](BOM.md) | Supplier links and quantities for one complete gamepad |
| [Build notes](ASSEMBLY.md) | PCB orientation, harness mapping, fits and bench sequence |
| [Universal Grip](electrical/Grip) · [Shoulder PCB](electrical/Shoulder) · [Gerbers](electrical/fabrication) | Two identical Grip PCBs, two shoulders and one carrier. Grip boards are 1.2 mm |
| [Blender](mechanical/Tab5.blend) · [generator](mechanical/build.py) | Assembly, separate collections, materials, studio and cameras |
| [Seven STL files](mechanical/print) | Two shells, two decks, two retention channels and one plunger design printed 14 times |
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

* [inputs.hpp](main/inputs.hpp) extends espp::Ads1x15 to start both ADS1015 conversions before collecting either result. [The paired scan](main/stick_pair.hpp) repeats this for A0 and A1 each iteration and neutralizes a failed stick independently. espp::Joystick applies measured centers and a circular dead zone. [buttons.hpp](main/buttons.hpp) services both banks on a shared GPIO4 interrupt, rechecks a low line, debounces each switch with two samples and polls for recovery every eight idle reports.
* [gamepad.hpp](main/gamepad.hpp) uses espp::GamepadInputReport for the descriptor and payload, with report ID 1. D-pad opposites cancel. Buttons 1–10 are A, B, X, Y, L1, R1, Back, Start, L3, R3. L2 and R2 send full-scale or zero. The physical triggers are digital.
* [main.cpp](main/main.cpp) starts espp::UsbDevice, runs a nominal 4 ms espp::Task and logs startup with espp::Logger. Actual cadence depends on I²C timing, scheduling and host polling.
* On the Tab5, initialize the [ESPP board support](https://github.com/esp-cpp/espp/tree/v1.6.0/components/m5stack-tab5), call initialize_io_expanders() once and set_usb_a_power(true), then start [espp::UsbHost](https://github.com/esp-cpp/espp/tree/v1.6.0/components/usb_host/example). See the [host callback example](host/README.md). A host application must consume the reports.

**Private testing only** for the shared [1209:0001 USB test ID](https://pid.codes/1209/0001/). Obtain and configure your own allocated pair before distributing or manufacturing devices.

## Rebuild and verify

Each main push regenerates the printed parts, Blender assembly and system renders, checks the three KiCad designs and publishes [the assembly site](https://finger563.github.io/tab5-gamepad/). Pull requests build the same downloadable artifact without deploying. Open the interactive BOM for the [carrier](https://finger563.github.io/tab5-gamepad/Tab5/ibom.html), [universal Grip](https://finger563.github.io/tab5-gamepad/Grip/ibom.html) or [Shoulder](https://finger563.github.io/tab5-gamepad/Shoulder/ibom.html) to locate parts and check off assembly. The shoulder assembly still uses wire lands. Use the shopping list for orderable parts, quantities across duplicate boards and accessories.

The [hardware workflow](.github/workflows/hardware.yml) plots the checked-in KiCad projects so edits in KiCad are preserved. Per board it exports Gerbers and separate drill files, IPC-D-356, a bare-board STEP, schematic and layer PDFs, component and placement CSVs, InteractiveHtmlBom and three PNG views. The placement reference is the part center or stick shaft, in mm using KiCad's drawing origin. CI compares the carrier and Grip mounting drills, rear IC and passive centers, stick shafts and PH connector positions against both Blender assemblies and checks video chapter names. Placement files include carrier R1 and R2 for reference only. Leave those positions empty. The Grip also has a [rear paste layer](https://finger563.github.io/tab5-gamepad/Grip/Grip-B_Paste.gbr), [SMT BOM](https://finger563.github.io/tab5-gamepad/Grip/smt-bom.csv) and [SMT placement list](https://finger563.github.io/tab5-gamepad/Grip/smt-placement.csv). Inspect the 1:1 layers at actual size.

To reproduce the site locally, check out [InteractiveHtmlBom v2.13.0](https://github.com/openscopeproject/InteractiveHtmlBom/tree/v2.13.0) into the ignored directory `build/ibom`. Run the model and gauge generators, clearance checks and both animation builds below. Run `python electrical/publish.py` using KiCad 10's Python. Serve `build/site` or open its index.html. The site includes checksums and an offline archive.

Use a fresh checkout or commit edits first. Both generators overwrite their outputs. The KiCad generator uses KiCad 10's bundled Python with pcbnew. Its custom router is specific to this layout. Check any changed layout in the editor.

```sh
blender --background --python-exit-code 1 --python mechanical/build.py
blender --background --python-exit-code 1 --python mechanical/gauges.py
python mechanical/check.py
python -m pip install scipy==1.17.1
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/latch_check.py
python mechanical/flex.py
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/clearance.py
for sample in short long inset; do
  blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/clearance.py -- "$sample"
done
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- assembly check save
blender -b mechanical/Tab5.blend --python-exit-code 1 -P mechanical/animate.py -- docking check save
python electrical/build.py
python electrical/build.py Grip
python electrical/build.py Shoulder
python electrical/fabricate.py
```

Blender 5.3 and KiCad 10 were used for A6. [Harness CI](mechanical/clearance.py) checks 16 paths against one another, the printed gauges, the ICs, pads and passives per grip, lug and screw geometry, estimated solder tails and the enclosure. It tests four lead-length cases, shoulder insertion, locator and shelf geometry, populated Grip closure and M2 driver access, then writes nominal and variant CSVs. [The animation check](mechanical/animate.py) also tests the rail installation sweep. Each exported mesh passed a welded-edge and connected-component check. The shell test also checks the inner and outer palm radii at the midsection. KiCad returned zero ERC, DRC, unconnected pad and schematic parity findings. The custom symbols use passive pins and only the six new surface-mount footprints include courtyards. The checks cannot validate pin functions, body interference or cable fit.

The [Grip schematic](electrical/Grip/Grip.kicad_sch) owns the original and Basic-passive JLCPCB sourcing fields. [Editing and ordering instructions](electrical/JLCPCB.md) cover syncing the PCB and generating both BOMs in CI. The optional Grip generator requires the existing schematic and KiCad CLI to preserve these fields.

## Design references and license

The [M5Stack specifications](https://docs.m5stack.com/en/core/Tab5) and [official body mesh](https://github.com/m5stack/M5_Hardware/tree/master/Products/C145_Tab5/Structures) informed the clearances. The tablet, battery, switches and electronic parts in Blender are simplified reference geometries. This is an independent project.

Copyright © 2026 finger563. Hardware design, assembly, renders and documentation are licensed under [CERN-OHL-P-2.0](LICENSES/CERN-OHL-P-2.0.txt), without warranty. Software, generator scripts and template-derived files use the [MIT license](LICENSES/MIT.txt). The template retains its esp-cpp copyright. Dependencies remain under their respective licenses.
