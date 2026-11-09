// Keep the published no-retry kernel frozen. Reuse its arithmetic and decoder.
#define main historical_main
#include "../2026-11-05_pim_h0_h1_peff_mc/src/kernel.cpp"
#undef main

using Events = std::map<int, std::vector<Event>>;
struct Checkpoint {
    int state;
    std::vector<i64> delta, raw_delta;
};

static void add_site(Events& events, int channel, int update, int bit) {
    events[channel].push_back({update, bit});
}

static Checkpoint check(const Fixture& f, const Events& events, int L, int mode,
                        int lane, int group, int segment, bool literal) {
    const int begin = segment * (L / 8), end = begin + L / 8;
    const int slots = f.g + 3;
    const int base_lane = (group % (64 / slots)) * slots;
    std::vector<i64> data(f.g);
    std::array<i64, 3> checks{};
    i64 effective = 0;
    const std::vector<Event> empty;
    for (int local = 0; local < f.C; ++local) {
        const int channel = group * f.C + local;
        const int role = f.role_of(local);
        const auto it = events.find(channel);
        const int hard_mode = base_lane + role == lane ? mode : 0;
        const i64 value = f.accum(channel, begin, end, hard_mode,
                                  it == events.end() ? empty : it->second, literal, effective);
        if (role < f.g) data[role] = value;
        else checks[role - f.g] += value * (i64(1) << (7 * (local - f.offset[role - f.g])));
    }
    auto raw = data;
    const int state = decode(f, data, checks);
    data.resize(std::min(f.g, f.M - group * f.g));
    raw.resize(data.size());
    for (int r = 0; r < int(data.size()); ++r) {
        const auto clean = f.clean(group * f.C + r, begin, end);
        data[r] -= clean; raw[r] -= clean;
    }
    return {state, std::move(data), std::move(raw)};
}

static void first(const Fixture& f, const Events& events, int L, int mode, int lane) {
    const int segments = f.N / L, slots = f.g + 3;
    // Unaffected checkpoints have zero syndrome and zero delta.
    std::set<std::pair<int, int>> touched;
    if (mode)
        for (int group = lane / slots; group < f.G; group += 64 / slots)
            for (int segment = 0; segment < segments; ++segment)
                touched.emplace(group, segment);
    for (const auto& entry : events)
        for (auto event : entry.second)
            touched.emplace(entry.first / f.C, event.update / (L / 8));

    std::vector<i64> delta(f.M), raw_delta(f.M);
    int corrected = 0;
    bool comma = false;
    std::cout << "{\"failed\":[";
    for (const auto& location : touched) {
        const int group = location.first, segment = location.second;
        const auto tuple = check(f, events, L, mode, lane, group, segment, false);
        for (int r = 0; r < int(tuple.delta.size()); ++r)
            delta[group * f.g + r] += tuple.delta[r];
        for (int r = 0; r < int(tuple.raw_delta.size()); ++r)
            raw_delta[group * f.g + r] += tuple.raw_delta[r];
        corrected += tuple.state == 1;
        if (tuple.state >= 2) {
            if (comma) std::cout << ',';
            comma = true;
            std::cout << '[' << group << ',' << segment << ',' << tuple.state << ',';
            deltas(std::cout, tuple.delta);
            std::cout << ']';
        }
    }
    std::cout << "],\"corrected\":" << corrected << ",\"delta\":";
    deltas(std::cout, delta);
    std::cout << ",\"raw_delta\":"; deltas(std::cout, raw_delta);
    std::cout << "}\n" << std::flush;
}

int main(int argc, char** argv) {
    if (argc != 3 || std::string(argv[1]) != "session") return historical_main(argc, argv);
    try {
        const Fixture fixture(argv[2]);
        std::string line;
        while (std::getline(std::cin, line)) {
            std::istringstream command(line);
            std::string operation;
            int L, mode, lane;
            if (!(command >> operation >> L >> mode >> lane) || L < 64 || L > 4096 ||
                (L & (L - 1)) || mode < 0 || mode > 5 || lane < 0 || lane >= 64)
                throw std::runtime_error("invalid replay command header");
            if (operation == "many") {
                int literal, count;
                if (!(command >> literal >> count) || literal < 0 || literal > 1 || count < 0 || count > fixture.G)
                    throw std::runtime_error("invalid batch header");
                std::cout << '[';
                for (int i = 0; i < count; ++i) {
                    int group, segment, n;
                    if (!(command >> group >> segment >> n) || group < 0 || group >= fixture.G ||
                        segment < 0 || segment >= fixture.N / L || n < 0)
                        throw std::runtime_error("invalid batch checkpoint");
                    Events events; int prior = -1;
                    for (int j = 0; j < n; ++j) {
                        int site;
                        if (!(command >> site) || site <= prior || site >= fixture.C * (L / 8) * 32)
                            throw std::runtime_error("invalid batch sites");
                        prior = site;
                        add_site(events, group * fixture.C + site / ((L / 8) * 32),
                                 segment * (L / 8) + (site / 32) % (L / 8), site % 32);
                    }
                    const auto tuple = check(fixture, events, L, mode, lane, group, segment, literal);
                    if (i) std::cout << ',';
                    std::cout << "{\"state\":" << tuple.state << ",\"delta\":";
                    deltas(std::cout, tuple.delta); std::cout << '}';
                }
                std::string extra;
                if (command >> extra) throw std::runtime_error("extra batch fields");
                std::cout << "]\n" << std::flush; continue;
            }
            int group = 0, segment = 0, literal = 0;
            if (operation == "retry") {
                if (!(command >> group >> segment >> literal) || group < 0 || group >= fixture.G ||
                    segment < 0 || segment >= fixture.N / L || literal < 0 || literal > 1)
                    throw std::runtime_error("invalid replay checkpoint");
            } else if (operation != "first") {
                throw std::runtime_error("invalid replay operation");
            }
            Events events;
            const int span = operation == "first" ? fixture.U : L / 8;
            const int fields = operation == "first" ? fixture.G * fixture.C : fixture.C;
            int site, previous = -1;
            while (command >> site) {
                if (site <= previous || site >= fields * span * 32)
                    throw std::runtime_error("invalid or unsorted fault site");
                previous = site;
                add_site(events, group * fixture.C + site / (span * 32),
                         segment * span + (site / 32) % span, site % 32);
            }
            if (!command.eof()) throw std::runtime_error("invalid fault encoding");
            if (operation == "first") first(fixture, events, L, mode, lane);
            else {
                const auto tuple = check(fixture, events, L, mode, lane, group, segment, literal);
                std::cout << "{\"state\":" << tuple.state << ",\"delta\":";
                deltas(std::cout, tuple.delta);
                std::cout << "}\n" << std::flush;
            }
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
