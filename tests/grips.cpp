// SPDX-License-Identifier: MIT
#include "../main/buttons.hpp"
#include "../main/stick_pair.hpp"
#include <cassert>
#include <string>

struct FakeAdc {
  std::string &trace;
  char name;
  std::array<float, 2> mv;
  unsigned channel{};
  bool fail_start{}, fail_y{};
  void start(unsigned axis, std::error_code &ec) {
    channel = axis;
    trace += name;
    if (fail_start)
      ec = std::make_error_code(std::errc::io_error);
  }
  float finish_mv(std::error_code &ec) {
    trace += channel ? 'y' : 'x';
    if (channel && fail_y)
      ec = std::make_error_code(std::errc::io_error);
    return mv[channel];
  }
};

int main() {
  constexpr std::array<unsigned, 8> order{0, 3, 1, 2, 5, 4, 6, 7};
  for (unsigned i = 0; i < 8; ++i)
    assert(pad::left_keys(static_cast<uint8_t>(1u << i)) == (1u << order[i]));
  std::string trace;
  FakeAdc l{trace, 'L', {-2, 1650}}, r{trace, 'R', {3400, 0}};
  constexpr pad::Axes centers{2000, 2001, 2002, 2003};
  auto read = [&] { return pad::scan_pair(l, r, centers); };
  assert(read() == (pad::Axes{0, 2047.5f, 4095, 0}));
  assert(trace == "LRxxLRyy");
  r.fail_y = true;
  assert(read() == (pad::Axes{0, 2047.5f, 2002, 2003}));
  r.fail_y = false;
  l.fail_start = true;
  trace.clear();
  assert(read() == (pad::Axes{2000, 2001, 4095, 0}));
  assert(trace == "LRxRy");
}
