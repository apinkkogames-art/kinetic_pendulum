# ADR 02A — foreground export and resource policy

12 November 2026 · Asia/Jakarta · IMPLEMENTED; owner UAT PENDING.

The 02A prompt explicitly permits a transparent pause policy when concurrent live
playback and offline synthesis are unsafe. A real POCO_F5_PRO API36 candidate
export while playing accumulated substantial AudioTrack underruns (8,591 shown
in the native Composer). Its 30-second WAV still matched the earlier paused
export SHA-256 exactly, but byte correctness does not establish smooth playback.
The old concurrent candidate is not the final supported behavior.

Decision: explain before confirmation that live playback pauses for export.
After the singleton gate accepts the request, PendulumViewModel invokes the
existing AudioEngine.pause (no reset, no composition/Room write). The export has
its own immutable PcmSynth starting at frame zero. Completion/cancellation keeps
live transport paused at its prior position. User presses Play to resume; never
automatically restart after backgrounding or an external player. SAF already
pauses the live engine through the existing Activity.onPause behavior.

The full opaque export dialog also suspends the hidden GL surface and resumes
its rendering on dismissal/foreground lifecycle. It does not change audio phase,
the selected animation, palette, parameters or the GL renderer source.

No service/background-export promise. Actual onStop cancels rendering unless
isChangingConfigurations; ordinary rotation retains the application-owned job.
OS process death cannot run Kotlin finally; a durable journal recovers only
owned, still-pending MediaStore URIs on next initialization. Published media are
never cleaned by this recovery. SAF providers have no atomic pending contract:
process death or unsupported provider deletion can leave an incomplete selected
document; the UI reports deletion failure on cooperative cancellation/error.
No automatic retry or queue. No system-volume changes.
