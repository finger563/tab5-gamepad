// SPDX-License-Identifier: MIT
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <system_error>

namespace pad {
using Axes = std::array<float, 4>;

// The input task owns both ADCs. Start both conversions before collecting either.
template <typename Adc> Axes scan_pair(Adc &left, Adc &right, const Axes &center) {
  Axes result = center;
  std::array<Adc *, 2> devices{&left, &right};
  std::array<std::error_code, 2> errors{};
  for (unsigned axis = 0; axis < 2; ++axis) {
    for (unsigned i = 0; i < 2; ++i)
      if (!errors[i])
        devices[i]->start(axis, errors[i]);
    for (unsigned i = 0; i < 2; ++i) {
      if (errors[i])
        continue;
      const float mv = devices[i]->finish_mv(errors[i]);
      result[2 * i + axis] = std::clamp(mv, 0.f, 3300.f) * (4095.f / 3300.f);
    }
  }
  for (unsigned i = 0; i < 2; ++i)
    if (errors[i]) {
      result[2 * i] = center[2 * i];
      result[2 * i + 1] = center[2 * i + 1];
    }
  return result;
}
} // namespace pad
