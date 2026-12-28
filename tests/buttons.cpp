// SPDX-License-Identifier: MIT
#include "../main/buttons.hpp"
#include <cassert>
#include <cstddef>

using State = pad::Buttons::State;
struct FakeBus {
  State pressed{};
  unsigned reads{};
  bool fault{};
  pad::Buttons *interrupt_during_read{};
  bool read(int address, uint8_t *data, std::size_t size) {
    assert(size == 1 && address == 0x20 + int(reads % 2));
    ++reads;
    *data = ~pressed[address - 0x20];
    if (interrupt_during_read) {
      interrupt_during_read->notify();
      interrupt_during_read = nullptr;
    }
    return !(fault && address == 0x21);
  }
};

int main() {
  pad::Buttons keys;
  FakeBus bus;
  auto scan = [&] { return keys.update(bus, false); };
  assert(scan() == State{} && bus.reads == 2);
  assert(scan() == State{} && bus.reads == 2); // idle
  bus.pressed = {0x18, 0xa1};
  keys.notify();
  keys.notify();
  assert(scan() == State{} && bus.reads == 4);
  assert(scan() == bus.pressed && bus.reads == 6); // no second edge needed
  bus.pressed = {};
  assert(keys.update(bus, true) == (State{0x18, 0xa1})); // low even if edge was missed
  assert(scan() == State{});
  bus.pressed = {0, 1};
  for (int i = 0; i < 7; ++i)
    assert(scan() == State{});
  assert(bus.reads == 10);
  assert(scan() == State{} && bus.reads == 12); // recovery poll
  assert(scan() == bus.pressed);
  keys.notify();
  bus.interrupt_during_read = &keys;
  assert(scan() == bus.pressed);
  bus.fault = true;
  assert(scan() == State{} && bus.reads == 18); // failed bank releases
  bus.fault = false;
  keys.notify();
  assert(scan() == State{});
  bus.pressed = {};
  assert(scan() == State{}); // bounce
}
