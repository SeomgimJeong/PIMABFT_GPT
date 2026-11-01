#include <cstdint>
#include <cstddef>
extern "C" uint64_t independent_fnv1a64(const unsigned char* bytes, size_t n) {
    uint64_t h=14695981039346656037ULL;
    for(size_t i=0;i<n;++i)h=(h^uint64_t(bytes[i]))*1099511628211ULL;
    return h;
}
