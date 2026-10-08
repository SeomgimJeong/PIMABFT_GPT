#include "abft.hpp"
#include <iostream>
#include <sstream>

namespace {
void emit_vector(const std::vector<piec::i64>& v) {
  std::cout << '[';
  for (std::size_t j = 0; j < v.size(); ++j) {
    if (j) std::cout << ',';
    std::cout << v[j];
  }
  std::cout << ']';
}
}
int main() {
  try {
    std::string line;
    while (std::getline(std::cin, line)) {
      std::istringstream in(line);
      int g, r;
      piec::i64 p;
      if (!(in >> g >> r >> p)) throw std::invalid_argument("expected G r p codeword...");
      piec::Code code(g, r, p);
      std::vector<piec::i64> raw(g + r);
      for (auto& value : raw) if (!(in >> value)) throw std::invalid_argument("missing codeword symbol");
      std::string extra;
      if (in >> extra) throw std::invalid_argument("extra input tokens");
      const auto d = code.decode(raw);
      std::cout << "{\"decision\":\"" << piec::decision_name(d.decision)
                << "\",\"position\":" << d.position << ",\"delta\":" << d.delta
                << ",\"candidates\":" << d.candidates << ",\"syndrome\":";
      emit_vector(d.syndrome);
      std::cout << ",\"codeword\":";
      emit_vector(d.codeword);
      std::cout << ",\"integer_codeword\":";
      emit_vector(code.integer_reconstruction(raw, d));
      std::cout << "}\n";
    }
  } catch (const std::exception& error) {
    std::cerr << "probe: " << error.what() << '\n';
    return 1;
  }
}
