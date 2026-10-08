#include "../common/abft.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <random>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
using piec::Code;
using piec::Decoded;
using piec::Decision;
using piec::i64;
using piec::i128;
constexpr i64 wide_prime = 2305843009213693951LL;
constexpr i64 i32_min = -2147483648LL;
constexpr i64 i32_max = 2147483647LL;

struct Options {
    std::filesystem::path out;
    std::uint64_t events = 1000;
    std::vector<std::uint64_t> seeds{20261008, 20261009, 20261010};
    std::vector<int> groups{4, 8, 16, 32};
    std::vector<int> rs{2, 3};
    std::vector<i64> fields{0, 257, 65521, wide_prime};
    bool exhaustive = false;
    bool self_test = false;
    bool skip_constructed = false, skip_sampled = false;
};

std::vector<std::string> split(const std::string& s, char sep = ',') {
    std::vector<std::string> out;
    std::istringstream in(s);
    std::string part;
    while (std::getline(in, part, sep)) {
        if (part.empty()) throw std::invalid_argument("empty list element");
        out.push_back(part);
    }
    if (out.empty()) throw std::invalid_argument("empty list");
    return out;
}

std::uint64_t number(const std::string& s) {
    if (s.empty() || s[0] == '-') throw std::invalid_argument("expected nonnegative integer: " + s);
    std::size_t used = 0;
    const auto n = std::stoull(s, &used);
    if (used != s.size()) throw std::invalid_argument("invalid integer: " + s);
    return n;
}

Options parse(int argc, char** argv) {
    Options o;
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        const auto value = [&]() -> std::string {
            if (++i == argc) throw std::invalid_argument("missing value for " + arg);
            return argv[i];
        };
        if (arg == "--out") o.out = value();
        else if (arg == "--events") o.events = number(value());
        else if (arg == "--seeds") {
            o.seeds.clear();
            for (const auto& s : split(value())) o.seeds.push_back(number(s));
        } else if (arg == "--groups") {
            o.groups.clear();
            for (const auto& s : split(value())) {
                const auto n = number(s);
                if (n != 4 && n != 8 && n != 16 && n != 32)
                    throw std::invalid_argument("groups must be 4,8,16,32");
                o.groups.push_back(static_cast<int>(n));
            }
        } else if (arg == "--rs") {
            o.rs.clear();
            for (const auto& s : split(value())) {
                const auto n = number(s);
                if (n != 2 && n != 3) throw std::invalid_argument("rs must be 2,3");
                o.rs.push_back(static_cast<int>(n));
            }
        } else if (arg == "--fields") {
            o.fields.clear();
            for (const auto& s : split(value())) {
                if (s == "integer" || s == "exact" || s == "0") o.fields.push_back(0);
                else if (s == "gf257" || s == "257") o.fields.push_back(257);
                else if (s == "gf65521" || s == "65521") o.fields.push_back(65521);
                else if (s == "gf61" || s == "2305843009213693951") o.fields.push_back(wide_prime);
                else throw std::invalid_argument("unsupported field: " + s);
            }
        } else if (arg == "--exhaustive") o.exhaustive = true;
        else if (arg == "--skip-constructed") o.skip_constructed = true;
        else if (arg == "--skip-sampled") o.skip_sampled = true;
        else if (arg == "--self-test") o.self_test = true;
        else if (arg == "--help") {
            std::cout << "decoder_safety --out DIR [--events N] [--seeds N,N] "
                         "[--groups 4,8,16,32] [--rs 2,3] [--fields integer,257,65521,gf61] "
                         "[--exhaustive] [--skip-constructed] [--skip-sampled] [--self-test]\n"
                         "events is per sampled fault class, seed, G, r and field. "
                         "Exhaustive always adds G4/GF257, r2 and r3, <=2-symbol cases.\n";
            std::exit(0);
        } else throw std::invalid_argument("unknown option: " + arg);
    }
    if (o.events == 0 || o.events > 100000000)
        throw std::invalid_argument("events must be in 1..100000000");
    if (!o.self_test && o.out.empty()) throw std::invalid_argument("--out is required");
    for (const auto& v : {o.groups, o.rs}) {
        if (std::set<int>(v.begin(), v.end()).size() != v.size())
            throw std::invalid_argument("duplicate group");
    }
    if (std::set<i64>(o.fields.begin(), o.fields.end()).size() != o.fields.size())
        throw std::invalid_argument("duplicate field");
    if (std::set<std::uint64_t>(o.seeds.begin(), o.seeds.end()).size() != o.seeds.size())
        throw std::invalid_argument("duplicate seed");
    return o;
}

std::string field_name(i64 p) {
    return p == 0 ? "integer" : "GF" + std::to_string(p);
}

template<class T>
std::string list(const std::vector<T>& v, char sep = ';') {
    std::ostringstream out;
    for (std::size_t j = 0; j < v.size(); ++j) {
        if (j) out << sep;
        out << v[j];
    }
    return out.str();
}

std::string json_array(const std::vector<i64>& v) {
    return "[" + list(v, ',') + "]";
}

void require(bool condition, const std::string& what) {
    if (!condition) throw std::runtime_error("assertion failed: " + what);
}

struct Metrics {
    std::uint64_t events = 0, pass = 0, corrected = 0, retry = 0;
    std::uint64_t raw_no_cw_change = 0, field_no_cw_change = 0, raw_no_data_change = 0;
    std::uint64_t pass_correct_raw = 0, ce_correct_raw = 0, pass_wrong_raw = 0, correction_wrong_raw = 0;
    std::uint64_t accepted_wrong_checksum_raw = 0, accepted_wrong_codeword_raw = 0;
    std::uint64_t accepted_wrong_data_field = 0, accepted_wrong_cw_field = 0;
    std::uint64_t accepted_wrong_checksum_field = 0, correction_wrong_field = 0;
    std::uint64_t field_ce = 0;
    std::array<std::uint64_t, 4> qraw{}, qfield{};

    void add(const Metrics& m) {
        events += m.events; pass += m.pass; corrected += m.corrected; retry += m.retry;
        raw_no_cw_change += m.raw_no_cw_change; field_no_cw_change += m.field_no_cw_change;
        raw_no_data_change += m.raw_no_data_change; pass_correct_raw += m.pass_correct_raw;
        ce_correct_raw += m.ce_correct_raw; pass_wrong_raw += m.pass_wrong_raw;
        correction_wrong_raw += m.correction_wrong_raw;
        accepted_wrong_checksum_raw += m.accepted_wrong_checksum_raw;
        accepted_wrong_codeword_raw += m.accepted_wrong_codeword_raw;
        accepted_wrong_data_field += m.accepted_wrong_data_field;
        accepted_wrong_cw_field += m.accepted_wrong_cw_field;
        accepted_wrong_checksum_field += m.accepted_wrong_checksum_field;
        correction_wrong_field += m.correction_wrong_field; field_ce += m.field_ce;
        for (int i = 0; i < 4; ++i) { qraw[i] += m.qraw[i]; qfield[i] += m.qfield[i]; }
    }
};

struct RowKey {
    std::string scope, field, fault, delta, positions;
    int g = 0, r = 0;
    std::uint64_t seed = 0;
    bool raw_valid = true, sampled = true;
    bool operator<(const RowKey& o) const {
        return std::tie(scope, field, g, r, seed, fault, delta, positions, raw_valid, sampled) <
               std::tie(o.scope, o.field, o.g, o.r, o.seed, o.fault, o.delta, o.positions, o.raw_valid, o.sampled);
    }
};

Metrics evaluate(const Code& c, const std::vector<i64>& golden_raw,
                 const std::vector<i64>& observed_raw, const Decoded& d, bool raw_valid = true) {
    const auto golden = [&]() {
        std::vector<i64> v;
        for (const auto x : golden_raw) v.push_back(c.norm(x));
        return v;
    }();
    Metrics m;
    m.events = 1;
    unsigned qraw = 0, qfield = 0;
    bool raw_changed = false, field_changed = false;
    for (int j = 0; j < c.g + c.r; ++j) {
        raw_changed |= observed_raw[j] != golden_raw[j];
        field_changed |= c.norm(observed_raw[j]) != golden[j];
        if (j < c.g) {
            qraw += observed_raw[j] != golden_raw[j];
            qfield += c.norm(observed_raw[j]) != golden[j];
        }
    }
    m.qraw[std::min(qraw, 3U)] = 1;
    m.qfield[std::min(qfield, 3U)] = 1;
    m.raw_no_cw_change = !raw_changed;
    m.field_no_cw_change = !field_changed;
    m.raw_no_data_change = qraw == 0;
    if (d.decision == Decision::Retry) { m.retry = 1; return m; }
    const bool corr = d.decision == Decision::Corrected;
    m.corrected = corr; m.pass = !corr;
    bool field_data_ok = true, field_checksum_ok = true;
    for (int j = 0; j < c.g; ++j) field_data_ok &= d.codeword[j] == golden[j];
    for (int j = c.g; j < c.g + c.r; ++j) field_checksum_ok &= d.codeword[j] == golden[j];
    m.accepted_wrong_data_field = !field_data_ok;
    m.accepted_wrong_checksum_field = !field_checksum_ok;
    m.accepted_wrong_cw_field = !field_data_ok || !field_checksum_ok;
    m.correction_wrong_field = corr && m.accepted_wrong_cw_field;
    m.field_ce = corr && !m.accepted_wrong_cw_field;
    if (raw_valid) {
        const auto after = c.integer_reconstruction(observed_raw, d);
        bool raw_data_ok = true, raw_checksum_ok = true;
        for (int j = 0; j < c.g; ++j) raw_data_ok &= after[j] == golden_raw[j];
        for (int j = c.g; j < c.g + c.r; ++j) raw_checksum_ok &= after[j] == golden_raw[j];
        m.pass_correct_raw = !corr && raw_data_ok;
        m.ce_correct_raw = corr && raw_data_ok;
        m.pass_wrong_raw = !corr && !raw_data_ok;
        m.correction_wrong_raw = corr && !raw_data_ok;
        m.accepted_wrong_checksum_raw = !raw_checksum_ok;
        m.accepted_wrong_codeword_raw = !raw_data_ok || !raw_checksum_ok;
    }
    return m;
}

class Recorder {
public:
    explicit Recorder(const std::filesystem::path& out) : out_(out) {
        for (const auto* name : {"results.csv", "position_results.csv", "counterexamples.jsonl", "config.json"})
            if (std::filesystem::exists(out / name))
                throw std::invalid_argument("refusing to overwrite engine output: " + (out / name).string());
        std::filesystem::create_directories(out);
        traces_.open(out / "counterexamples.jsonl");
        if (!traces_) throw std::runtime_error("cannot open counterexamples.jsonl");
    }

    void record(const RowKey& key, const Code& c, const std::vector<i64>& golden,
                const std::vector<i64>& observed, const Decoded& decoded) {
        const auto m = evaluate(c, golden, observed, decoded, key.raw_valid);
        add(key, m);
        const bool interesting = !key.sampled || m.pass_wrong_raw || m.correction_wrong_raw ||
                                 m.accepted_wrong_cw_field;
        const auto trace_key = key.field + ":" + std::to_string(key.g) + ":" +
                               std::to_string(key.r) + ":" + key.fault;
        if (interesting && trace_count_[trace_key]++ < 2) {
            traces_ << "{\"scope\":\"" << key.scope << "\",\"field\":\"" << key.field
                    << "\",\"g\":" << c.g << ",\"r\":" << c.r << ",\"seed\":" << key.seed
                    << ",\"fault_class\":\"" << key.fault << "\",\"delta_family\":\"" << key.delta
                    << "\",\"positions\":\"" << key.positions << "\",\"golden_raw\":" << json_array(golden)
                    << ",\"observed_raw\":" << json_array(observed)
                    << ",\"decoded_field\":" << json_array(decoded.codeword)
                    << ",\"decoded_raw_centered_lift\":" << json_array(c.integer_reconstruction(observed, decoded))
                    << ",\"syndrome\":" << json_array(decoded.syndrome)
                    << ",\"decision\":\"" << piec::decision_name(decoded.decision)
                    << "\",\"correction_position_zero_based\":" << decoded.position
                    << ",\"correction_delta_field\":" << decoded.delta
                    << ",\"raw_wrong_accepted_data\":" << (m.pass_wrong_raw + m.correction_wrong_raw)
                    << ",\"raw_wrong_accepted_checksum\":" << m.accepted_wrong_checksum_raw
                    << ",\"raw_wrong_accepted_codeword\":" << m.accepted_wrong_codeword_raw
                    << ",\"field_wrong_accepted_codeword\":" << m.accepted_wrong_cw_field << "}\n";
        }
    }

    void add(RowKey key, const Metrics& m) {
        positions_[key].add(m);
        key.positions = "ALL";
        rows_[key].add(m);
    }

    void finish() {
        write_csv(out_ / "results.csv", rows_);
        write_csv(out_ / "position_results.csv", positions_);
        traces_.close();
    }

private:
    std::filesystem::path out_;
    std::ofstream traces_;
    std::map<RowKey, Metrics> rows_, positions_;
    std::map<std::string, unsigned> trace_count_;

    static void write_csv(const std::filesystem::path& file, const std::map<RowKey, Metrics>& rows) {
        std::ofstream out(file);
        if (!out) throw std::runtime_error("cannot open CSV: " + file.string());
        out << "scope,field,g,r,seed,fault_class,delta_family,positions,events,raw_counts_valid,"
               "pass,corrected,retry,raw_no_codeword_change,field_no_codeword_change,raw_no_data_change,"
               "pass_correct_data_raw,ce_correct_data_raw,pass_wrong_data_raw,accepted_wrong_correction_raw,"
               "sdc_data_raw,accepted_wrong_checksum_raw,accepted_wrong_codeword_raw,"
               "accepted_wrong_data_field,accepted_wrong_codeword_field,"
               "accepted_wrong_checksum_field,accepted_wrong_correction_field,ce_codeword_field,"
               "q_data_raw_0,q_data_raw_1,q_data_raw_2,q_data_raw_ge3,"
               "q_data_field_0,q_data_field_1,q_data_field_2,q_data_field_ge3,"
               "iid_zero_raw_sdc_95_approx_upper\n";
        for (const auto& [k, m] : rows) {
            out << k.scope << ',' << k.field << ',' << k.g << ',' << k.r << ',' << k.seed << ','
                << k.fault << ',' << k.delta << ',' << k.positions << ',' << m.events << ',' << k.raw_valid
                << ',' << m.pass << ',' << m.corrected << ',' << m.retry << ',';
            if (k.raw_valid) out << m.raw_no_cw_change;
            out << ',' << m.field_no_cw_change << ',';
            if (k.raw_valid) out << m.raw_no_data_change;
            out << ',';
            if (k.raw_valid) out << m.pass_correct_raw << ',' << m.ce_correct_raw << ',' << m.pass_wrong_raw
                                << ',' << m.correction_wrong_raw << ',' << m.pass_wrong_raw + m.correction_wrong_raw
                                << ',' << m.accepted_wrong_checksum_raw << ',' << m.accepted_wrong_codeword_raw;
            else out << ",,,,,,";
            out << ',' << m.accepted_wrong_data_field << ',' << m.accepted_wrong_cw_field << ','
                << m.accepted_wrong_checksum_field << ',' << m.correction_wrong_field << ',' << m.field_ce;
            for (const auto n : m.qraw) { out << ','; if (k.raw_valid) out << n; }
            for (const auto n : m.qfield) out << ',' << n;
            out << ',';
            if (k.sampled && k.raw_valid && m.events >= 30 && m.pass_wrong_raw + m.correction_wrong_raw == 0)
                out << (3.0 / static_cast<double>(m.events));
            out << '\n';
        }
    }
};

std::vector<int> choose(std::mt19937_64& rng, int first, int count, int wanted) {
    std::vector<int> result;
    for (int j = 0; j < count; ++j) result.push_back(first + j);
    for (int j = 0; j < wanted; ++j) {
        const auto n = std::uniform_int_distribution<int>(j, count - 1)(rng);
        std::swap(result[j], result[n]);
    }
    result.resize(wanted);
    std::sort(result.begin(), result.end());
    return result;
}

std::pair<std::string, i64> family(std::uint64_t event, bool bounded) {
    static const std::array<i64, 10> deltas{1, -1, 256, -256, 32768, -32768, 65536, -65536,
                                         2147483648LL, -2147483648LL};
    const auto n = event % (bounded ? 9 : 11);
    if (n == (bounded ? 8U : 10U)) return {bounded ? "random_bounded16" : "random_valid32", 0};
    return {"fixed_" + std::to_string(deltas[n]), deltas[n]};
}

i64 error_delta(std::mt19937_64& rng, i64 before, i64 fixed, bool bounded) {
    if (fixed) {
        require(before + fixed >= i32_min && before + fixed <= i32_max, "fixed delta signed32 validity");
        return fixed;
    }
    if (bounded) {
        i64 delta = 0;
        while (!delta) delta = std::uniform_int_distribution<i64>(-65536, 65536)(rng);
        require(before + delta >= i32_min && before + delta <= i32_max, "bounded delta signed32 validity");
        return delta;
    }
    i64 after = before;
    while (after == before) after = std::uniform_int_distribution<i64>(i32_min, i32_max)(rng);
    return after - before;
}

std::vector<i64> raw_encode(const Code& c, const std::vector<i64>& y) {
    Code exact(c.g, c.r);
    auto out = y;
    const auto z = exact.checks(y);
    out.insert(out.end(), z.begin(), z.end());
    return out;
}

void sampled(const Options& o, Recorder& recorder) {
    const std::vector<std::string> classes{
        "one_data", "two_data", "three_data", "one_checksum", "one_data_one_checksum",
        "two_checksum", "common_mode", "modulus_alias"};
    for (const auto p : o.fields) for (const auto g : o.groups) for (int r : o.rs) {
        Code c(g, r, p);
        for (const auto seed : o.seeds) for (std::size_t cls = 0; cls < classes.size(); ++cls) {
            const auto& fault = classes[cls];
            if (fault == "modulus_alias" && (p == 0 || p == wide_prime)) continue;
            // Mix each dimension into a separate reproducible pseudorandom stream.
            std::seed_seq sequence{static_cast<std::uint32_t>(seed), static_cast<std::uint32_t>(seed >> 32),
                                   static_cast<std::uint32_t>(p), static_cast<std::uint32_t>(p >> 32),
                                   static_cast<std::uint32_t>(g), static_cast<std::uint32_t>(r),
                                   static_cast<std::uint32_t>(cls)};
            std::mt19937_64 rng(sequence);
            for (std::uint64_t event = 0; event < o.events; ++event) {
                const bool common = fault == "common_mode";
                auto [delta_name, fixed] = family(event, common);
                if (fault == "modulus_alias") { delta_name = "fixed_modulus"; fixed = p; }
                std::vector<i64> y(g);
                for (auto& value : y) {
                    if (fixed == 2147483648LL) value = -std::uniform_int_distribution<i64>(1, 127)(rng);
                    else if (fixed == -2147483648LL) value = std::uniform_int_distribution<i64>(0, 127)(rng);
                    else value = std::uniform_int_distribution<i64>(-127, 127)(rng);
                }
                const auto golden = raw_encode(c, y);
                auto observed = golden;
                std::vector<int> positions;
                int nd = 0, nz = 0;
                if (fault == "one_data" || fault == "modulus_alias") nd = 1;
                else if (fault == "two_data") nd = 2;
                else if (fault == "three_data") nd = 3;
                else if (fault == "one_checksum") nz = 1;
                else if (fault == "two_checksum") nz = 2;
                else if (fault == "one_data_one_checksum") { nd = 1; nz = 1; }
                else if (common) nd = std::uniform_int_distribution<int>(1, 3)(rng);
                const auto dp = choose(rng, 0, g, nd);
                const auto zp = choose(rng, g, r, nz);
                positions.insert(positions.end(), dp.begin(), dp.end());
                positions.insert(positions.end(), zp.begin(), zp.end());
                for (const auto j : dp) observed[j] += error_delta(rng, observed[j], fixed, common);
                for (const auto j : zp) observed[j] += error_delta(rng, observed[j], fixed, false);
                if (common) {
                    std::vector<i64> changed_y(observed.begin(), observed.begin() + g);
                    const auto changed = raw_encode(c, changed_y);
                    for (int j = g; j < g + r; ++j) {
                        observed[j] = changed[j];
                        if (observed[j] != golden[j]) positions.push_back(j);
                    }
                }
                for (const auto x : golden) require(x >= i32_min && x <= i32_max, "golden signed32 symbol");
                for (const auto x : observed) require(x >= i32_min && x <= i32_max, "observed signed32 symbol");
                const auto decoded = c.decode(observed);
                if (common) require(decoded.decision == Decision::Pass, "common-mode cancellation must pass");
                if (fault == "modulus_alias") require(decoded.decision == Decision::Pass, "modulus alias must pass");
                recorder.record({"sampled_raw_and_field", field_name(p), fault, delta_name, list(positions),
                                 g, r, seed, true, true}, c, golden, observed, decoded);
            }
        }
    }
}

void constructed(const Options& o, Recorder& recorder) {
    for (const auto p : o.fields) for (const auto g : o.groups) for (int r : o.rs) {
        Code c(g, r, p);
        const auto golden = raw_encode(c, std::vector<i64>(g, 0));
        auto inject = [&](const std::string& name, const std::vector<std::pair<int, i64>>& edits,
                          Decision expected, bool wrong) {
            auto observed = golden;
            std::vector<int> positions;
            for (const auto& [j, delta] : edits) { observed[j] += delta; positions.push_back(j); }
            const auto decoded = c.decode(observed);
            require(decoded.decision == expected, name + " decision");
            const auto m = evaluate(c, golden, observed, decoded);
            require((m.pass_wrong_raw + m.correction_wrong_raw != 0) == wrong, name + " raw outcome");
            recorder.record({"constructed_raw_and_field", field_name(p), name, "constructed", list(positions),
                             g, r, 0, true, false}, c, golden, observed, decoded);
        };
        inject("constructed_two_data_1_3", {{0, 1}, {2, 1}},
               r == 2 ? Decision::Corrected : Decision::Retry, r == 2);
        std::vector<std::pair<int, i64>> coupled{{0, 1}};
        for (int j = 0; j < r; ++j) coupled.emplace_back(g + j, 1);
        inject("constructed_common_mode", coupled, Decision::Pass, true);
        inject("constructed_three_data_1_minus2_1", {{0, 1}, {1, -2}, {2, 1}},
               r == 2 ? Decision::Pass : Decision::Corrected, true);
        if (p == 257 || p == 65521)
            inject("constructed_modulus_alias", {{0, p}}, Decision::Pass, true);
        if (p == 0)
            inject("constructed_modulus65521_exact_control", {{0, 65521}}, Decision::Corrected, false);
        if (p == 257 || p == 65521)
            inject("constructed_single_data_noncanonical_lift", {{0, p + 1}}, Decision::Corrected, true);
    }
}

struct Candidate { int position = -1; int delta = 0; };

std::uint32_t syndrome_key(const std::array<int, 3>& s, int r) {
    return static_cast<std::uint32_t>(s[0] + 257 * s[1] + (r == 3 ? 257 * 257 * s[2] : 0));
}

void exhaustive(Recorder& recorder) {
    for (int r : {2, 3}) {
        Code c(4, r, 257);
        const int n = c.g + c.r;
        std::unordered_map<std::uint32_t, Candidate> candidates;
        std::vector<std::array<int, 3>> contributions(static_cast<std::size_t>(n) * 257);
        for (int position = 0; position < n; ++position) for (int delta = 1; delta < 257; ++delta) {
            std::array<int, 3> s{};
            for (int j = 0; j < r; ++j) s[j] = static_cast<int>(c.mul(c.columns[position][j], delta));
            contributions[static_cast<std::size_t>(position) * 257 + delta] = s;
            const auto key = syndrome_key(s, r);
            const auto [it, fresh] = candidates.emplace(key, Candidate{position, delta});
            if (!fresh) it->second.position = -2;
            std::vector<i64> received(n, 0);
            received[position] = delta;
            const auto d = c.decode(received);
            require(d.decision == Decision::Corrected && d.position == position && d.delta == delta,
                    "all exhaustive one-symbol syndromes agree with production decoder");
        }
        for (int first = 0; first < n; ++first) for (int second = first; second < n; ++second) {
            const bool one = first == second;
            RowKey key{"exhaustive_field_only", "GF257", one ? "exhaustive_one_symbol" : "exhaustive_two_symbol",
                       "all_nonzero_field_deltas", one ? std::to_string(first) : std::to_string(first) + ";" + std::to_string(second),
                       4, r, 0, false, false};
            Metrics totals;
            for (int da = 1; da < 257; ++da) for (int db = 1; db < (one ? 2 : 257); ++db) {
                const auto a = contributions[static_cast<std::size_t>(first) * 257 + da];
                std::array<int, 3> s = a;
                if (!one) {
                    const auto b = contributions[static_cast<std::size_t>(second) * 257 + db];
                    for (int j = 0; j < r; ++j) s[j] = (s[j] + b[j]) % 257;
                }
                const auto skey = syndrome_key(s, r);
                const auto it = candidates.find(skey);
                const bool zero = skey == 0;
                const bool correction = !zero && it != candidates.end() && it->second.position >= 0;
                Metrics m;
                m.events = 1;
                unsigned q = first < 4;
                if (!one) q += second < 4;
                m.qfield[std::min(q, 3U)] = 1;
                if (zero) m.pass = 1;
                else if (correction) m.corrected = 1;
                else m.retry = 1;
                if (zero || correction) {
                    bool data_ok = true, checksum_ok = true;
                    for (int position = 0; position < n; ++position) {
                        int e = (position == first ? da : 0) + (!one && position == second ? db : 0);
                        if (correction && position == it->second.position) e -= it->second.delta;
                        e = (e % 257 + 257) % 257;
                        if (position < 4) data_ok &= e == 0;
                        else checksum_ok &= e == 0;
                    }
                    m.accepted_wrong_data_field = !data_ok;
                    m.accepted_wrong_checksum_field = !checksum_ok;
                    m.accepted_wrong_cw_field = !data_ok || !checksum_ok;
                    m.correction_wrong_field = correction && m.accepted_wrong_cw_field;
                    m.field_ce = correction && !m.accepted_wrong_cw_field;
                }
                if (r == 3) require(m.accepted_wrong_cw_field == 0, "r3 exhaustive <=2-field-symbol safety");
                if ((da == 1 || da == 128 || da == 256) && (db == 1 || db == 128 || db == 256)) {
                    std::vector<i64> received(n, 0), golden(n, 0);
                    received[first] = da;
                    if (!one) received[second] = db;
                    const auto d = c.decode(received);
                    const auto reference = evaluate(c, golden, received, d, false);
                    require(m.pass == reference.pass && m.corrected == reference.corrected && m.retry == reference.retry &&
                            m.accepted_wrong_cw_field == reference.accepted_wrong_cw_field &&
                            m.accepted_wrong_data_field == reference.accepted_wrong_data_field,
                            "optimized exhaustive classifier agrees with production decoder pair probes");
                }
                totals.add(m);
            }
            recorder.add(key, totals);
        }
    }
}

void self_test() {
    std::size_t checks = 0;
    for (const auto p : std::array<i64, 4>{0, 257, 65521, wide_prime}) for (const auto g : {4, 8, 16, 32}) for (int r : {2, 3}) {
        Code c(g, r, p);
        std::vector<i64> y(g);
        for (int j = 0; j < g; ++j) y[j] = j % 2 ? -127 : 126;
        const auto golden = raw_encode(c, y);
        require(c.decode(golden).decision == Decision::Pass, "no-fault pass"); ++checks;
        for (int j = 0; j < g + r; ++j) for (const auto delta : {-65536LL, -256LL, -1LL, 1LL, 256LL, 65536LL}) {
            auto observed = golden;
            observed[j] += delta;
            const auto d = c.decode(observed);
            require(d.decision == Decision::Corrected, "all single errors are field corrected");
            require(d.codeword == c.encode(y), "single error field codeword recovery");
            if (p == 0 || p == wide_prime)
                require(c.integer_reconstruction(observed, d) == golden, "wide/exact raw recovery");
            ++checks;
        }
        auto observed = golden;
        observed[0] += 1; observed[2] += 1;
        const auto two = c.decode(observed);
        require(two.decision == (r == 2 ? Decision::Corrected : Decision::Retry), "two-data counterexample"); ++checks;
        if (r == 2) require(two.position == 1 && two.delta == 2, "r2 false +2 error at output position2");
        auto common = golden;
        common[0] += 1;
        for (int j = 0; j < r; ++j) common[g + j] += 1;
        require(c.decode(common).decision == Decision::Pass, "common mode pass"); ++checks;
        if (p == 257 || p == 65521) {
            auto alias = golden; alias[0] += p;
            require(c.decode(alias).decision == Decision::Pass, "modulus alias pass"); ++checks;
        }
        if (p == 65521) {
            auto checksum = golden; checksum[g] += 65536;
            const auto d = c.decode(checksum);
            const auto m = evaluate(c, golden, checksum, d);
            require(d.decision == Decision::Corrected && m.field_ce == 1,
                    "checksum +65536 is corrected in GF65521");
            require(m.ce_correct_raw == 1 && m.correction_wrong_raw == 0 &&
                    m.accepted_wrong_checksum_raw == 1 && m.accepted_wrong_codeword_raw == 1,
                    "checksum +65536 preserves data but leaves wrong raw checksum after centered lift");
            ++checks;
        }
        // Deterministic finite checks across every unordered full-codeword position pair.
        if (r == 3) for (int a = 0; a < g + r; ++a) for (int b = a + 1; b < g + r; ++b) {
            auto pair = golden; pair[a] += 1; pair[b] -= 1;
            require(c.decode(pair).decision == Decision::Retry, "r3 every two-symbol position pair DUE"); ++checks;
        }
    }
    std::cout << "self-test: " << checks << " assertions passed\n";
}

void metadata(const Options& o, double seconds) {
    std::ofstream out(o.out / "config.json");
    out << "{\n  \"experiment_id\": \"EXP-20261008-02\",\n"
        << "  \"events_per_sampled_class_seed_group_r_field\": " << o.events << ",\n"
        << "  \"seeds\": [" << list(o.seeds, ',') << "],\n  \"groups\": [" << list(o.groups, ',')
        << "],\n  \"field_moduli\": [" << list(o.fields, ',') << "],\n"
        << "  \"checksum_rows\": [" << list(o.rs, ',') << "],\n  \"exhaustive_g4_gf257_up_to_two\": " << (o.exhaustive ? "true" : "false")
        << ",\n  \"elapsed_seconds\": " << seconds
        << ",\n  \"raw_reconstruction\": \"centered field delta; small fields cannot uniquely recover signed32 differences\",\n"
        << "  \"golden_data_distribution\": \"uniform [-127,127], sign constrained for +/-2^31; injected replacements may span signed32\",\n"
        << "  \"checksum_model\": \"ideal exact integer weighted sums; sampled golden and observed symbols checked signed32-valid\",\n"
        << "  \"sdc_definition\": \"accepted wrong data, whether PASS or CORRECTED; checksum-only wrong state is reported separately\",\n"
        << "  \"scope\": \"abstract decoder, not physical MAC or cycle simulator; no hardware costs measured\"\n}\n";
}
} // namespace

int main(int argc, char** argv) {
    try {
        const auto o = parse(argc, argv);
        if (o.self_test) { self_test(); return 0; }
        const auto start = std::chrono::steady_clock::now();
        Recorder recorder(o.out);
        if (!o.skip_constructed) constructed(o, recorder);
        if (!o.skip_sampled) sampled(o, recorder);
        if (o.exhaustive) exhaustive(recorder);
        recorder.finish();
        const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
        metadata(o, elapsed);
        std::cout << "decoder safety results: " << o.out << " (" << elapsed << " seconds)\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "decoder_safety: " << e.what() << '\n';
        return 1;
    }
}
