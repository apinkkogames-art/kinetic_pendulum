# ADR 08B-R1: independent recording ad boundary

Owner continuation, 15 November 2026 (Asia/Jakarta), supersedes the original attached prompt's single 90-second shared clock **only for verified Hand/Face MP4 recording boundaries**. The owner explicitly requested that a completed recording not wait for the completed-session/Back interstitial cooldown, and that the ad appear after the finalization Lottie finishes, before the Save/Share destination.

## Decision

- NORMAL and ordinary Composer/Face WAV EXPORT retain their 90-second session-family cooldown. Verified Hand/Face MP4 RECORDING gets its own persisted 90-second family cooldown. A session-family impression does not reset or block the recording-family clock, and the reverse also holds.
- Keep one fullscreen lock, the global rolling cap of eight real interstitial impressions per hour, consent/epoch gate, cache readiness/expiry, and stable consumed IDs. App Open keeps its 90-second guard relative to every fullscreen, in both directions.
- Retain a separate **15-second global anti-sandwich guard** between different interstitial families. This is a conservative implementation safety default, not a Google-mandated numeric threshold. It does not require waiting for the normal 90-second Back/session cooldown. If any guard fails, continue immediately; never wait on the result screen to load an ad or expire a timer.
- Count real Start and manual Stop actions only after capture/mux verification succeeds. Automatic timeout does not invent a manual action. No aborted, failed, silent-invalid, interrupted or unverified capture creates a recording opportunity. No counting the same recording again on Save or Back.
- Finalized private MP4 exists and has passed the native media/music checks before the opportunity. Only an already-loaded ad may present before DESTINATION becomes interactive. Its dismissal/failure continues directly to Save to Gallery, Share, or Choose location. Finalization Lottie is genuine work, never an ad-loading delay.
- MediaStore publication and subsequent navigation do not create another recording ad. Face WAV retains its separate ordinary-export behavior and all applicable safeguards.
- Share from DESTINATION uses a verified private cache copy and a non-exported FileProvider restricted to `recording_share/`; Gallery publication is not implicit. The system chooser requires the user's own target selection. No automatic external sending, broad cache exposure or additional runtime permission.

This ADR authorizes only this correction inside 08B-R1. It does not authorize 08C, production advertising, release packaging, account changes, global phone settings or Git operations. Historical timing evidence remains intact and must be labeled as before this decision; new recording timing must be proved separately on POCO. Owner gate remains pending.
