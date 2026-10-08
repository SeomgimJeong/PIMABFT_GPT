#include "../common/abft.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace fs = std::filesystem;
using i64 = std::int64_t;
constexpr int ROWS = 64, COLS = 128;

struct Random {
    std::uint64_t state;
    std::uint64_t next() {
        auto z = (state += UINT64_C(0x9e3779b97f4a7c15));
        z = (z ^ (z >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
        z = (z ^ (z >> 27)) * UINT64_C(0x94d049bb133111eb);
        return z ^ (z >> 31);
    }
    std::uint64_t below(std::uint64_t n) {
        const auto threshold = -n % n;
        for (;;) { const auto v = next(); if (v >= threshold) return v % n; }
    }
};

struct Tile {
    std::vector<int> w, x;
    std::vector<i64> golden;
};

static Tile make_tile(std::uint64_t seed, int family, int tile) {
    Random rng{seed ^ (UINT64_C(0xd1b54a32d192ed03) * (family + 1))
                    ^ (UINT64_C(0x94d049bb133111eb) * (tile + 1))};
    Tile a{std::vector<int>(ROWS * COLS), std::vector<int>(COLS), std::vector<i64>(ROWS)};
    for (auto &v : a.w) v = static_cast<int>(rng.below(255)) - 127;
    for (auto &v : a.x) v = static_cast<int>(rng.below(255)) - 127;
    if (family == 1) {
        std::fill(a.x.begin(), a.x.end(), 0);
        a.x.at(rng.below(COLS)) = 127;
    } else if (family == 2) {
        const int sign = tile % 2 ? -1 : 1;
        for (auto &v : a.w) v = sign * (120 + static_cast<int>(rng.below(8)));
        for (auto &v : a.x) v = sign * (120 + static_cast<int>(rng.below(8)));
    }
    for (int j = 0; j < ROWS; ++j)
        for (int k = 0; k < COLS; ++k)
            a.golden[j] += static_cast<i64>(a.w[j * COLS + k]) * a.x[k];
    return a;
}

// Explicit conversion avoids implementation-defined uint32_t-to-int32_t casts.
static i64 signed32(std::uint32_t v) {
    return (v & UINT32_C(0x80000000)) ? static_cast<i64>(v) - INT64_C(4294967296) : v;
}
static std::uint32_t bits32(i64 v) { return static_cast<std::uint32_t>(v); }

struct Fault {
    std::string mode = "none";
    int lane = -1, row = -1, k = -1, bit = -1;
    bool transient() const { return mode == "transient_sign"; }
    bool active(int j, int step, int lanes) const {
        return lane >= 0 && j % lanes == lane && (!transient() || (j == row && step == k));
    }
};
struct InjectResult {
    std::vector<i64> y;
    std::uint64_t attempted = 0, changed = 0;
    int first_row = -1, first_k = -1;
};

struct Trace {
    std::ofstream stream;
    std::size_t limit = 256, written = 0;
    std::set<std::tuple<std::string, int, std::string, bool>> sampled;
    void event(std::uint64_t seed, const std::string &family, int tile, int lanes,
               const Fault &f, int row, int k, i64 before, i64 after) {
        if (!stream.is_open() || written >= limit || !sampled.emplace(family, lanes, f.mode, before != after).second) return;
        stream << seed << ',' << family << ',' << tile << ",S" << lanes << ',' << f.lane
               << ',' << f.mode << ',' << row << ',' << k << ',' << before << ',' << after
               << ',' << (before != after ? 1 : 0) << '\n';
        ++written;
    }
};

static InjectResult execute(const Tile &a, int lanes, const Fault &f, Trace *trace = nullptr,
                            std::uint64_t seed = 0, const std::string &family = "", int tile = 0) {
    InjectResult result{std::vector<i64>(ROWS)};
    for (int j = 0; j < ROWS; ++j) {
        std::uint32_t accumulator = 0;
        for (int k = 0; k < COLS; ++k) {
            i64 product = static_cast<i64>(a.w[j * COLS + k]) * a.x[k];
            const bool active = f.active(j, k, lanes);
            if (active && (f.mode == "multiplier_zero" || f.mode == "multiplier_sign" || f.transient())) {
                const i64 before = product;
                product = f.mode == "multiplier_zero" ? 0 : -product;
                ++result.attempted;
                result.changed += product != before;
                if (result.first_row < 0) { result.first_row = j; result.first_k = k; }
                if (trace) trace->event(seed, family, tile, lanes, f, j, k, before, product);
            }
            accumulator += bits32(product);  // Defined modulo 2^32.
            if (active && f.mode.rfind("acc_stuck", 0) == 0) {
                const auto before = accumulator;
                const auto mask = UINT32_C(1) << f.bit;
                accumulator = f.mode.rfind("acc_stuck0", 0) == 0 ? accumulator & ~mask : accumulator | mask;
                ++result.attempted;
                result.changed += accumulator != before;
                if (result.first_row < 0) { result.first_row = j; result.first_k = k; }
                if (trace) trace->event(seed, family, tile, lanes, f, j, k, signed32(before), signed32(accumulator));
            }
        }
        result.y[j] = signed32(accumulator);
    }
    return result;
}

// Compute the ideal checksum as (C W) x, with independent intermediate checksum rows.
static std::vector<i64> oracle(const Tile &a, int start, int g, int r) {
    std::vector<i64> z(r);
    for (int check = 0; check < r; ++check) {
        for (int k = 0; k < COLS; ++k) {
            i64 cw = 0;
            for (int local = 0; local < g; ++local) {
                const i64 j = local + 1;
                const i64 coefficient = check == 0 ? 1 : check == 1 ? j : j * j;
                cw += coefficient * a.w[(start + local) * COLS + k];
            }
            z[check] += cw * a.x[k];
        }
    }
    return z;
}

struct Counters {
    std::uint64_t cases = 0, data_clean_cases = 0, injection_no_effect_cases = 0;
    std::uint64_t operations_attempted = 0, operations_changed = 0, groups = 0;
    std::uint64_t q0 = 0, q1 = 0, q2 = 0, q3plus = 0, wrong_outputs = 0;
    std::uint64_t pass = 0, corrected = 0, due = 0, ce = 0, sdc = 0;
    std::uint64_t wrong_accepted_correction = 0, clean_accepted = 0;
    std::uint64_t qgt1_corrected = 0, qgt1_ce = 0, qgt1_sdc = 0;
};
using Key = std::tuple<std::uint64_t, std::string, std::string, int, int, std::string, std::string>;
static void record_group(Counters &c, const std::vector<i64> &gold, const std::vector<i64> &data,
                         const std::vector<i64> &z, const piec::Code &code) {
    std::size_t wrong = 0;
    for (int j = 0; j < code.g; ++j) wrong += gold[j] != data[j];
    ++c.groups;
    if (wrong == 0) ++c.q0; else if (wrong == 1) ++c.q1; else if (wrong == 2) ++c.q2; else ++c.q3plus;
    c.wrong_outputs += wrong;
    auto cw = data;
    cw.insert(cw.end(), z.begin(), z.end());
    const auto decoded = code.decode(cw);
    if (decoded.decision == piec::Decision::Retry) { ++c.due; return; }
    if (decoded.decision == piec::Decision::Pass) ++c.pass; else ++c.corrected;
    bool correct = true;
    for (int j = 0; j < code.g; ++j) correct &= decoded.codeword[j] == gold[j];
    if (correct) {
        if (wrong) ++c.ce; else ++c.clean_accepted;
    } else {
        ++c.sdc;
        c.wrong_accepted_correction += decoded.decision == piec::Decision::Corrected;
    }
    if (wrong > 1 && decoded.decision == piec::Decision::Corrected) {
        ++c.qgt1_corrected;
        if (correct) ++c.qgt1_ce; else ++c.qgt1_sdc;
    }
}

template <typename T> static void json_array(std::ostream &out, const std::vector<T> &v) {
    out << '[';
    for (std::size_t j = 0; j < v.size(); ++j) { if (j) out << ','; out << v[j]; }
    out << ']';
}
struct Fixtures {
    std::ofstream stream;
    std::size_t limit = 0, written = 0;
    std::set<std::tuple<std::string, int, std::string>> seen;
    void append(const Tile &a, const InjectResult &result, std::uint64_t seed,
                const std::string &family, int tile, int lanes, const Fault &fault) {
        if (written >= limit || !stream.is_open() || !seen.emplace(family, lanes, fault.mode).second) return;
        stream << "{\"experiment\":\"EXP-20261008-01\",\"seed\":" << seed
               << ",\"family\":\"" << family << "\",\"tile\":" << tile << ",\"lanes\":" << lanes
               << ",\"lane\":" << fault.lane << ",\"mode\":\"" << fault.mode
               << "\",\"transient_row\":" << fault.row << ",\"transient_k\":" << fault.k
               << ",\"operations_attempted\":" << result.attempted << ",\"operations_changed\":" << result.changed;
        stream << ",\"x\":"; json_array(stream, a.x);
        stream << ",\"weights\":"; json_array(stream, a.w);
        stream << ",\"golden\":"; json_array(stream, a.golden);
        stream << ",\"observed\":"; json_array(stream, result.y);
        stream << "}\n";
        ++written;
    }
};

static std::vector<Fault> persistent_faults(int lane) {
    std::vector<Fault> f{{"multiplier_zero", lane}, {"multiplier_sign", lane}};
    for (int bit : {0, 8, 16}) {
        f.push_back({"acc_stuck0_b" + std::to_string(bit), lane, -1, -1, bit});
        f.push_back({"acc_stuck1_b" + std::to_string(bit), lane, -1, -1, bit});
    }
    return f;
}

static void self_test() {
    if (signed32(UINT32_C(0xffffffff)) != -1 || signed32(UINT32_C(0x80000000)) != INT64_C(-2147483648))
        throw std::runtime_error("INT32 conversion self-test failed");
    for (int family = 0; family < 3; ++family) {
        const auto tile = make_tile(20261008, family, 0);
        for (int lanes : {4, 16}) {
            if (execute(tile, lanes, {}).y != tile.golden) throw std::runtime_error("No-fault MAC invariant failed");
            for (int lane = 0; lane < lanes; ++lane) {
                for (const auto &f : persistent_faults(lane)) {
                    const auto result = execute(tile, lanes, f);
                    if (result.attempted != static_cast<std::uint64_t>(ROWS / lanes * COLS) || result.changed > result.attempted)
                        throw std::runtime_error("Injection count invariant failed");
                    for (int j = 0; j < ROWS; ++j)
                        if (j % lanes != lane && result.y[j] != tile.golden[j])
                            throw std::runtime_error("Fault escaped its lane mapping");
                }
            }
            const Fault transient{"transient_sign", 0, 0, 0};
            const auto result = execute(tile, lanes, transient);
            if (result.attempted != 1) throw std::runtime_error("Transient count invariant failed");
            for (int j = 1; j < ROWS; ++j)
                if (result.y[j] != tile.golden[j]) throw std::runtime_error("Transient escaped target row");
        }
        for (int g : {4, 8, 16, 32}) for (int r : {2, 3}) {
            const piec::Code code(g, r, 0);
            for (int start = 0; start < ROWS; start += g) {
                const std::vector<i64> y(tile.golden.begin() + start, tile.golden.begin() + start + g);
                if (oracle(tile, start, g, r) != code.checks(y))
                    throw std::runtime_error("Independent (CW)x checksum invariant failed");
                const auto cw = code.encode(y);
                const auto decoded = code.decode(cw);
                if (decoded.decision != piec::Decision::Pass || decoded.codeword != cw)
                    throw std::runtime_error("No-fault decoder invariant failed");
            }
        }
    }
    // All-one tile gives an exact, input-independent footprint for sign-inverting each lane.
    Tile ones{std::vector<int>(ROWS * COLS, 1), std::vector<int>(COLS, 1), std::vector<i64>(ROWS, COLS)};
    for (int lanes : {4, 16}) for (int lane = 0; lane < lanes; ++lane) {
        const auto result = execute(ones, lanes, {"multiplier_sign", lane});
        for (int g : {4, 8, 16, 32}) for (int start = 0; start < ROWS; start += g) {
            int wrong = 0, expected = 0;
            for (int j = start; j < start + g; ++j) {
                wrong += result.y[j] != ones.golden[j];
                expected += j % lanes == lane;
            }
            if (wrong != expected) throw std::runtime_error("Physical lane footprint invariant failed");
        }
    }
    std::cout << "MAC self-tests passed: defined INT32 arithmetic, all modes and lanes, transient locality, independent oracle, S4/S16 footprints.\n";
}

struct Options {
    fs::path out;
    int tiles = 10, transients = 10, fixtures = 0, trace_limit = 256;
    std::vector<std::uint64_t> seeds{20261008, 20261009, 20261010, 20261011, 20261012};
    std::vector<int> families{0, 1, 2};
    bool self_test = false;
};
static int nonnegative(const std::string &v, const std::string &name) {
    std::size_t used = 0;
    const auto n = std::stoll(v, &used);
    if (used != v.size() || n < 0 || n > 1000000) throw std::runtime_error("Invalid " + name);
    return static_cast<int>(n);
}
static Options options(int argc, char **argv) {
    Options o;
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        if (arg == "--self-test") { o.self_test = true; continue; }
        if (arg == "--help") {
            std::cout << "mac_lane --out DIR [--tiles 10] [--seeds 20261008,...] [--families 0,1,2] [--transients 10] [--fixtures 60] [--trace-limit 256] [--self-test]\n";
            std::exit(0);
        }
        if (i + 1 == argc) throw std::runtime_error("Missing value for " + arg);
        const std::string value = argv[++i];
        if (arg == "--out") o.out = value;
        else if (arg == "--tiles") o.tiles = nonnegative(value, arg);
        else if (arg == "--transients") o.transients = nonnegative(value, arg);
        else if (arg == "--fixtures") o.fixtures = nonnegative(value, arg);
        else if (arg == "--trace-limit") o.trace_limit = nonnegative(value, arg);
        else if (arg == "--families") {
            o.families.clear();
            std::istringstream values(value);
            std::string s;
            while (std::getline(values, s, ',')) {
                const auto family = nonnegative(s, arg);
                if (family > 2) throw std::runtime_error("--families must be 0,1,2");
                o.families.push_back(family);
            }
            if (o.families.empty() || std::set<int>(o.families.begin(), o.families.end()).size() != o.families.size())
                throw std::runtime_error("Families must be nonempty and distinct");
        }
        else if (arg == "--seeds") {
            o.seeds.clear();
            std::istringstream values(value);
            std::string s;
            while (std::getline(values, s, ',')) {
                if (s.empty() || s[0] == '-') throw std::runtime_error("Invalid seed");
                std::size_t used = 0;
                const auto seed = std::stoull(s, &used);
                if (used != s.size()) throw std::runtime_error("Invalid seed");
                o.seeds.push_back(seed);
            }
            if (o.seeds.empty() || std::set<std::uint64_t>(o.seeds.begin(), o.seeds.end()).size() != o.seeds.size())
                throw std::runtime_error("Seeds must be nonempty and distinct");
        } else throw std::runtime_error("Unknown argument " + arg);
    }
    if (!o.tiles && !o.self_test) throw std::runtime_error("--tiles must be positive");
    if (o.out.empty() && !o.self_test) throw std::runtime_error("--out is required");
    return o;
}

static void run(const Options &o) {
    fs::create_directories(o.out);
    if (fs::exists(o.out / "results.csv")) throw std::runtime_error("Refusing to overwrite existing results.csv");
    Trace trace;
    trace.limit = o.trace_limit;
    trace.stream.open(o.out / "injection_trace.csv");
    trace.stream << "seed,family,tile,map,lane,mode,row,k,before,after,changed\n";
    std::ofstream cases(o.out / "fault_cases.csv");
    cases << "seed,family,tile,map,lane,mode,persistence,transient_row,transient_k,operations_attempted,operations_changed,wrong_output_count,wrong_output_rows,wrong_rows_bitmask,first_injection_row,first_injection_k,persistent_k_first,persistent_k_last\n";
    Fixtures fixtures;
    fixtures.limit = o.fixtures;
    if (o.fixtures) fixtures.stream.open(o.out / "fixtures.jsonl");
    std::map<Key, Counters> all;
    const std::array<std::string, 3> families{{"uniform_signed", "one_hot_x", "high_same_sign"}};
    const auto started = std::chrono::steady_clock::now();
    std::uint64_t total_physical_cases = 0, total_tiles = 0;
    for (auto seed : o.seeds) for (int family : o.families) for (int tile_id = 0; tile_id < o.tiles; ++tile_id) {
        const auto a = make_tile(seed, family, tile_id);
        ++total_tiles;
        std::map<std::pair<int, int>, std::vector<std::vector<i64>>> oracles;
        for (int g : {4, 8, 16, 32}) for (int r : {2, 3}) {
            auto &zs = oracles[{g, r}];
            const piec::Code code(g, r, 0);
            for (int start = 0; start < ROWS; start += g) {
                zs.push_back(oracle(a, start, g, r));
                const std::vector<i64> gold(a.golden.begin() + start, a.golden.begin() + start + g);
                if (zs.back() != code.checks(gold)) throw std::runtime_error("Oracle disagreed with exact golden data");
            }
        }
        for (int lanes : {4, 16}) {
            const auto nofault = execute(a, lanes, {});
            if (nofault.y != a.golden) throw std::runtime_error("No-fault output mismatch");
            fixtures.append(a, nofault, seed, families[family], tile_id, lanes, {});
            std::vector<Fault> faults;
            for (int lane = 0; lane < lanes; ++lane) {
                const auto persistent = persistent_faults(lane);
                faults.insert(faults.end(), persistent.begin(), persistent.end());
            }
            Random events{seed ^ (static_cast<std::uint64_t>(family + 1) << 48)
                               ^ (static_cast<std::uint64_t>(tile_id + 1) << 16) ^ static_cast<std::uint64_t>(lanes)};
            for (int n = 0; n < o.transients; ++n) {
                const int row = static_cast<int>(events.below(ROWS));
                const int k = static_cast<int>(events.below(COLS));
                faults.push_back({"transient_sign", row % lanes, row, k});
            }
            for (const auto &f : faults) {
                const auto result = execute(a, lanes, f, &trace, seed, families[family], tile_id);
                ++total_physical_cases;
                fixtures.append(a, result, seed, families[family], tile_id, lanes, f);
                const bool data_clean = result.y == a.golden;
                std::uint64_t wrong_rows = 0;
                int wrong_count = 0;
                std::string wrong_row_list;
                for (int row = 0; row < ROWS; ++row) if (result.y[row] != a.golden[row]) {
                    wrong_rows |= UINT64_C(1) << row;
                    if (wrong_count) wrong_row_list += ';';
                    wrong_row_list += std::to_string(row);
                    ++wrong_count;
                }
                cases << seed << ',' << families[family] << ',' << tile_id << ",S" << lanes << ',' << f.lane
                      << ',' << f.mode << ',' << (f.transient() ? "single_operation" : "entire_tile")
                      << ',' << f.row << ',' << f.k << ',' << result.attempted << ',' << result.changed
                      << ',' << wrong_count << ",\"" << wrong_row_list << "\"," << wrong_rows << ',' << result.first_row << ',' << result.first_k
                      << ',' << (f.transient() ? -1 : 0) << ',' << (f.transient() ? -1 : COLS - 1) << '\n';
                for (int g : {4, 8, 16, 32}) for (int r : {2, 3}) {
                    auto &c = all[{seed, families[family], "S" + std::to_string(lanes), g, r, f.mode,
                                  f.transient() ? "single_operation" : "entire_tile"}];
                    ++c.cases;
                    c.data_clean_cases += data_clean;
                    c.injection_no_effect_cases += result.changed == 0;
                    c.operations_attempted += result.attempted;
                    c.operations_changed += result.changed;
                    const piec::Code code(g, r, 0);
                    for (int start = 0; start < ROWS; start += g) {
                        const std::vector<i64> gold(a.golden.begin() + start, a.golden.begin() + start + g);
                        const std::vector<i64> data(result.y.begin() + start, result.y.begin() + start + g);
                        record_group(c, gold, data, oracles.at({g, r}).at(start / g), code);
                    }
                }
            }
        }
        // These are algebraic controls, not faults in an actual checksum MAC execution.
        for (const std::string mode : {"synthetic_checksum_only", "synthetic_correlated"})
            for (int g : {4, 8, 16, 32}) for (int r : {2, 3}) {
                auto &c = all[{seed, families[family], "SYNTHETIC", g, r, mode, "synthetic_final_symbols"}];
                ++c.cases;
                c.data_clean_cases += mode == "synthetic_checksum_only";
                const piec::Code code(g, r, 0);
                for (int start = 0; start < ROWS; start += g) {
                    const std::vector<i64> gold(a.golden.begin() + start, a.golden.begin() + start + g);
                    auto data = gold;
                    auto z = oracles.at({g, r}).at(start / g);
                    if (start == 0) {
                        if (mode == "synthetic_checksum_only") ++z[0];
                        else { ++data[0]; for (auto &v : z) ++v; }  // Local j=1 => C e=(1,1,1).
                    }
                    record_group(c, gold, data, z, code);
                }
            }
    }
    std::ofstream csv(o.out / "results.csv");
    csv << "seed,family,map,g,r,mode,persistence,cases,data_clean_cases,injection_no_effect_cases,operations_attempted,operations_changed,groups,q0,q1,q2,q3plus,wrong_outputs,PASS,CORRECTED,DUE,CE,SDC,wrong_accepted_correction,clean_accepted,qgt1_corrected,qgt1_CE,qgt1_SDC,checksum_row_ratio,qgt1_probability_all,qgt1_probability_data_affected\n";
    for (const auto &[key, c] : all) {
        const auto &[seed, family, map, g, r, mode, persistence] = key;
        if (c.groups != c.q0 + c.q1 + c.q2 + c.q3plus || c.groups != c.pass + c.corrected + c.due
                || c.groups != c.ce + c.sdc + c.due + c.clean_accepted || c.wrong_accepted_correction > c.sdc)
            throw std::runtime_error("Metric partition invariant failed");
        csv << seed << ',' << family << ',' << map << ',' << g << ',' << r << ',' << mode << ',' << persistence
            << ',' << c.cases << ',' << c.data_clean_cases << ',' << c.injection_no_effect_cases
            << ',' << c.operations_attempted << ',' << c.operations_changed << ',' << c.groups
            << ',' << c.q0 << ',' << c.q1 << ',' << c.q2 << ',' << c.q3plus << ',' << c.wrong_outputs
            << ',' << c.pass << ',' << c.corrected << ',' << c.due << ',' << c.ce << ',' << c.sdc
            << ',' << c.wrong_accepted_correction << ',' << c.clean_accepted
            << ',' << c.qgt1_corrected << ',' << c.qgt1_ce << ',' << c.qgt1_sdc
            << ',' << static_cast<double>(r) / g
            << ',' << static_cast<double>(c.q2 + c.q3plus) / c.groups << ',';
        const auto affected = c.groups - c.q0;
        if (affected) csv << static_cast<double>(c.q2 + c.q3plus) / affected; else csv << "NA";
        csv << '\n';
    }
    const auto elapsed = std::chrono::duration<double>(std::chrono::steady_clock::now() - started).count();
    std::ofstream manifest(o.out / "config.json");
    manifest << "{\n  \"experiment\": \"EXP-20261008-01\",\n  \"tiles_per_seed_family\": " << o.tiles
             << ",\n  \"seeds\": "; json_array(manifest, o.seeds);
    manifest << ",\n  \"transients_per_tile_map\": " << o.transients
             << ",\n  \"total_tiles\": " << total_tiles << ",\n  \"physical_fault_cases\": " << total_physical_cases
             << ",\n  \"fixture_count\": " << fixtures.written << ",\n  \"trace_events_written\": " << trace.written
             << ",\n  \"trace_event_limit\": " << o.trace_limit << ",\n  \"elapsed_seconds\": " << elapsed
             << ",\n  \"rng\": \"SplitMix64 with rejection sampling\",\n  \"kernel\": {\"rows\":64,\"columns\":128},\n"
             << "  \"precision\": {\"inputs\":\"INT8 [-127,127]\",\"accumulator\":\"INT32 wrapping\",\"golden\":\"exact INT64\"},\n"
             << "  \"families\": [";
    for (std::size_t i = 0; i < o.families.size(); ++i) {
        if (i) manifest << ',';
        manifest << '\"' << families[o.families[i]] << '\"';
    }
    manifest << "],\n"
             << "  \"groups\": [4,8,16,32],\n  \"r\": [2,3],\n  \"maps\": [\"S4\",\"S16\"],\n"
             << "  \"persistent_modes\": [\"multiplier_zero\",\"multiplier_sign\",\"acc_stuck0_b0\",\"acc_stuck1_b0\",\"acc_stuck0_b8\",\"acc_stuck1_b8\",\"acc_stuck0_b16\",\"acc_stuck1_b16\"],\n"
             << "  \"transient_mode\":\"transient_sign\",\n  \"checksum\": \"exact INT64 (CW)x independent oracle\",\n"
             << "  \"decoder\": \"full codeword H=[C|-I], unique integer singleton candidate; verify after correction\",\n"
             << "  \"trace_sampling\":\"first event per input family/map/mode/local-change flag, bounded by trace_event_limit\",\n"
             << "  \"synthetic_controls\": [\"checksum0+=1 in group0\",\"data0+=1 and checksum+=C*error in group0\"],\n"
             << "  \"mapping_status\": \"S4 and S16 are illustrative; no physical feasibility claim\"\n}\n";
    if (!csv || !cases || !manifest || !trace.stream || (o.fixtures && !fixtures.stream)) throw std::runtime_error("Writing outputs failed");
    std::cout << "Wrote " << all.size() << " metric strata from " << total_tiles << " tiles and "
              << total_physical_cases << " physical fault cases in " << elapsed << " seconds to " << o.out << '\n';
}

int main(int argc, char **argv) {
    try {
        const auto o = options(argc, argv);
        if (o.self_test) self_test();
        if (!o.out.empty()) run(o);
        return 0;
    } catch (const std::exception &e) { std::cerr << "mac_lane: " << e.what() << '\n'; return 1; }
}
