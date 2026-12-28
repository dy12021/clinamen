// Escapement. Procedural brass, enamel and pearl automaton.
// World-space units follow the dial. Positive Y is up, positive Z faces the viewer.
#include "optics.hpp"
#include "flowers.hpp"
#include <io.h>
#include <fcntl.h>

void scene(float seconds) {
    t = max(0.f, seconds);
    float dt = max(0.f, t - .095f);
    spin = .194f * dt + .81f * (1 - expf(-dt * 1.28f)) - .24f * (1 - expf(-dt * 4.64f)) +
           .27f * sm(.36f, 1.95f, t);
    verts.clear();
    tris.clear();
    flares.clear();
    clockwork();
    gearTrain();
    for (int j = 0; j < 5; j++)
        stems(j);
    for (int j = 0; j < 5; j++)
        flower(j);
    atmosphere();
    render();
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "render size from to [step] [1|3], writes raw RGB24 to stdout\n");
        return 2;
    }
    W = atoi(argv[1]);
    sw = max(1024, min(2720, int(W * 1.52f)));
    int from = atoi(argv[2]), to = atoi(argv[3]), step = argc > 4 ? atoi(argv[4]) : 1;
    const bool motion = argc > 5 && atoi(argv[5]) == 3;
    const int samples = motion ? 3 : 1;
    if (W < 256 || W > 4096 || to <= from || step <= 0)
        return 2;
    verts.reserve(1000000);
    tris.reserve(1500000);
    _setmode(_fileno(stdout), _O_BINARY);
    vector<unsigned short> sum(W * W * 3);
    for (int i = from; i < to; i += step) {
        auto start = chrono::steady_clock::now();
        if (motion)
            std::fill(sum.begin(), sum.end(), 0);
        for (int j = 0; j < samples; j++) {
            // A triangular subpixel pattern combines spatial and shutter sampling.
            offsetX = motion ? (j - 1) * .327f : 0;
            offsetY = motion ? (j == 0 ? 0 : j == 1 ? .327f : -.327f) : 0;
            float timing = motion ? (j - 1) * .115f : 0;
            // Clock-tip glints hold the previous exposure. Compute that time explicitly so
            // an isolated frame matches the same frame in the original three-lane render.
            float glintFrame = motion ? (j == 0 ? i - 3 + .115f : i + (j - 2) * .115f) : float(i);
            sunrise = sm(3.f, 9.3f, glintFrame / 30.f);
            scene((i + timing) / 30.f);
            if (motion)
                for (size_t k = 0; k < pixels.size(); k++)
                    sum[k] += pixels[k];
        }
        if (motion)
            for (size_t k = 0; k < pixels.size(); k++)
                pixels[k] = static_cast<unsigned char>((sum[k] + 1) / 3);
        auto now = chrono::steady_clock::now();
        if (fwrite(pixels.data(), 1, pixels.size(), stdout) != pixels.size())
            return 1;
        fprintf(stderr, "frame %03d  %d faces  total %.3f s\n", i, (int)tris.size(),
                chrono::duration<float>(now - start).count());
    }
    return 0;
}
