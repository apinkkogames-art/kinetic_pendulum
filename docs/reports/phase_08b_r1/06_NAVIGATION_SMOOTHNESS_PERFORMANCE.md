# Navigation and performance

Single-route entry animation: 210ms forward, 180ms return to Home, alpha +10dp; platform reduced animation respected. The old live CameraX/EGL surface is disposed before mounting the new route. No artificial ad loading screen. Existing camera/result sub-state architecture is retained; no navigation framework migration.

Physical navigation runner exercised Home -> Songs/Settings/Hand hub/Face hub/Templates/Creations -> Home and Composer exit with playback stopped. Detailed assertion results are in physical_navigation evidence. Instrumentation/screenshots and SDK initialization can affect this sample; no matched pre-change numeric baseline exists. Therefore these numbers are Android HWUI statistics, not OpenGL presentation FPS or proof of an improvement percentage.

Method: reset gfxinfo for this package, collect framestats before the instrumented process exits. An earlier after-process-exit dump was unusable and is not treated as zero jank.

```
Total frames rendered: 387
Janky frames: 28 (7.24%)
Janky frames (legacy): 371 (95.87%)
50th percentile: 16ms
90th percentile: 133ms
95th percentile: 200ms
99th percentile: 300ms
Number Missed Vsync: 3
Number High input latency: 696
50th gpu percentile: 2ms
90th gpu percentile: 5ms
95th gpu percentile: 12ms
99th gpu percentile: 15ms
Total frames rendered: 366
Janky frames: 22 (6.01%)
Janky frames (legacy): 356 (97.27%)
50th percentile: 16ms
90th percentile: 150ms
95th percentile: 200ms
99th percentile: 300ms
Number Missed Vsync: 2
Number High input latency: 672
50th gpu percentile: 2ms
90th gpu percentile: 5ms
95th gpu percentile: 10ms
99th gpu percentile: 15ms
Total frames rendered: 5
Janky frames: 2 (40.00%)
Janky frames (legacy): 5 (100.00%)
50th percentile: 38ms
90th percentile: 133ms
95th percentile: 133ms
99th percentile: 133ms
Number Missed Vsync: 1
Number High input latency: 6
50th gpu percentile: 12ms
90th gpu percentile: 12ms
95th gpu percentile: 12ms
99th gpu percentile: 12ms
Total frames rendered: 5
Janky frames: 1 (20.00%)
Janky frames (legacy): 3 (60.00%)
50th percentile: 31ms
90th percentile: 42ms
95th percentile: 42ms
99th percentile: 42ms
Number Missed Vsync: 0
Number High input latency: 5
50th gpu percentile: 2ms
90th gpu percentile: 15ms
95th gpu percentile: 15ms
99th gpu percentile: 15ms
Total frames rendered: 4
Janky frames: 0 (0.00%)
Janky frames (legacy): 0 (0.00%)
50th percentile: 14ms
90th percentile: 14ms
95th percentile: 14ms
99th percentile: 14ms
Number Missed Vsync: 0
Number High input latency: 3
50th gpu percentile: 1ms
90th gpu percentile: 1ms
95th gpu percentile: 1ms
99th gpu percentile: 1ms
Total frames rendered: 4
Janky frames: 2 (50.00%)
Janky frames (legacy): 4 (100.00%)
50th percentile: 24ms
90th percentile: 24ms
95th percentile: 24ms
99th percentile: 24ms
Number Missed Vsync: 0
Number High input latency: 5
50th gpu percentile: 2ms
90th gpu percentile: 2ms
95th gpu percentile: 2ms
99th gpu percentile: 2ms
Total frames rendered: 3
Janky frames: 1 (33.33%)
Janky frames (legacy): 3 (100.00%)
50th percentile: 21ms
90th percentile: 32ms
95th percentile: 32ms
99th percentile: 32ms
Number Missed Vsync: 0
Number High input latency: 5
50th gpu percentile: 1ms
90th gpu percentile: 14ms
95th gpu percentile: 14ms
99th gpu percentile: 14ms
```

Audio/export samples record real AudioTrack diagnostics; owner reported the bounded Hand sample clean. No full-volume/headphone/thermal/long-duration or optical-latency certification. Measured jank is nonzero and the HWUI tail includes large frame times; smoothness is not a blanket numeric PASS. No new audio callback logging, synthesis change, display Hz change or live-FPS-to-export coupling.

References: [Compose animation](https://developer.android.com/develop/ui/compose/animation/quick-guide), [FrameTimingMetric](https://developer.android.com/topic/performance/benchmarking/macrobenchmark-metrics).
