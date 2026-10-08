#pragma once

#include <algorithm>
#include <cstdint>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>

namespace piec {
using i64 = std::int64_t;
using i128 = __int128_t;
enum class Decision { Pass, Corrected, Retry };
inline const char* decision_name(Decision d) {
  return d == Decision::Pass ? "PASS" : d == Decision::Corrected ? "CORRECTED" : "RETRY";
}
struct Decoded {
  Decision decision = Decision::Retry;
  std::vector<i64> codeword;
  std::vector<i64> syndrome;
  int position = -1;
  i64 delta = 0;
  std::size_t candidates = 0;
};

// This is an exact-integer / prime-field model. It does not model FP arithmetic.
// H=[C|-I], with C_j=(1,j[,j*j]), j=1..g. Syndrome sign is Cy-z.
class Code {
 public:
  const int g, r;
  const i64 p;  // 0: checked exact integer arithmetic; otherwise prime-field arithmetic.
  const std::vector<std::vector<i64>> columns;

  Code(int group, int checks_count, i64 prime = 0)
      : g(group), r(checks_count), p(prime), columns(make_columns(group, checks_count, prime)) {}

  i64 norm(i128 value) const {
    if (p) {
      value %= p;
      if (value < 0) value += p;
      return static_cast<i64>(value);
    }
    return checked(value);
  }
  i64 add(i64 a, i64 b) const { return norm(static_cast<i128>(a) + b); }
  i64 sub(i64 a, i64 b) const { return norm(static_cast<i128>(a) - b); }
  i64 mul(i64 a, i64 b) const { return norm(static_cast<i128>(a) * b); }

  std::vector<i64> checks(const std::vector<i64>& data) const {
    if (data.size() != static_cast<std::size_t>(g)) throw std::invalid_argument("wrong data size");
    std::vector<i64> z(r, 0);
    for (int a = 0; a < r; ++a) {
      i128 sum = 0;
      for (int j = 0; j < g; ++j) sum += static_cast<i128>(columns[j][a]) * norm(data[j]);
      z[a] = norm(sum);
    }
    return z;
  }
  std::vector<i64> encode(const std::vector<i64>& data) const {
    auto z = checks(data);
    std::vector<i64> cw;
    cw.reserve(g + r);
    for (i64 y : data) cw.push_back(norm(y));
    cw.insert(cw.end(), z.begin(), z.end());
    return cw;
  }
  std::vector<i64> syndrome(const std::vector<i64>& cw) const {
    if (cw.size() != static_cast<std::size_t>(g + r)) throw std::invalid_argument("wrong codeword size");
    std::vector<i64> s(r, 0);
    for (int a = 0; a < r; ++a) {
      i128 sum = 0;
      for (int j = 0; j < g + r; ++j) sum += static_cast<i128>(columns[j][a]) * norm(cw[j]);
      s[a] = norm(sum);
    }
    return s;
  }
  Decoded decode(const std::vector<i64>& received) const {
    Decoded d;
    d.syndrome = syndrome(received);
    d.codeword.reserve(received.size());
    for (i64 value : received) d.codeword.push_back(norm(value));
    if (std::all_of(d.syndrome.begin(), d.syndrome.end(), [](i64 x) { return x == 0; })) {
      d.decision = Decision::Pass;
      return d;
    }
    for (int j = 0; j < g + r; ++j) {
      int pivot = 0;
      while (columns[j][pivot] == 0) ++pivot;
      // First nonzero H coordinate is +1 (data) or -1 (checksum).
      const i64 delta = columns[j][pivot] == 1 ? d.syndrome[pivot] : sub(0, d.syndrome[pivot]);
      bool match = delta != 0;
      for (int a = 0; a < r && match; ++a) match = mul(columns[j][a], delta) == d.syndrome[a];
      if (match) {
        ++d.candidates;
        d.position = j;
        d.delta = delta;
      }
    }
    if (d.candidates == 1) {
      d.codeword[d.position] = sub(d.codeword[d.position], d.delta);
      const auto after = syndrome(d.codeword);
      if (!std::all_of(after.begin(), after.end(), [](i64 x) { return x == 0; }))
        throw std::logic_error("candidate did not restore code equations");
      d.decision = Decision::Corrected;
    } else {
      d.position = -1;
      d.delta = 0;
    }
    return d;
  }
  // Explicit recovery policy: subtract the centered representative of the inferred
  // error. Equality in a small prime field alone is NOT exact integer recovery.
  std::vector<i64> integer_reconstruction(const std::vector<i64>& received, const Decoded& d) const {
    auto raw = received;
    if (d.decision == Decision::Corrected) {
      i64 error = d.delta;
      if (p && error > p / 2) error -= p;
      raw.at(d.position) = checked(static_cast<i128>(raw.at(d.position)) - error);
    }
    return raw;
  }

 private:
  static i64 checked(i128 value) {
    if (value < std::numeric_limits<i64>::min() || value > std::numeric_limits<i64>::max())
      throw std::overflow_error("exact arithmetic exceeds INT64; use a wider reference");
    return static_cast<i64>(value);
  }
  static std::vector<std::vector<i64>> make_columns(int g, int r, i64 p) {
    if (g < 1 || g > 64 || (r != 2 && r != 3)) throw std::invalid_argument("require 1<=G<=64 and r=2 or 3");
    if (p != 0 && p != 257 && p != 65521 && p != 2305843009213693951LL)
      throw std::invalid_argument("unsupported prime; use 0/257/65521/2305843009213693951");
    std::vector<std::vector<i64>> h(g + r, std::vector<i64>(r, 0));
    for (int j = 0; j < g; ++j) {
      h[j][0] = 1;
      h[j][1] = j + 1;
      if (r == 3) h[j][2] = static_cast<i64>(j + 1) * (j + 1);
    }
    for (int a = 0; a < r; ++a) h[g + a][a] = -1;
    return h;
  }
};
}  // namespace piec
