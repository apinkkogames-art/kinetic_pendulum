# Legacy data, templates and export regression

Baseline is NO_GIT_REPO with 1,845 hashed non-generated files. Exactly nine existing
source files change for the score seam;1,836 other baseline files remain identical.
No owner file is deleted. PROTECTED_BASELINE_VALIDATION.json lists exact changes.
KineticCatalog (all19 geometry formulas/Templates/eight palette mappings), original
assets, manifest/permissions, Gradle/JDK/SDK/app ID/signing setup, Room entity/DAO
schema, both export controllers and prior reports/authority remain unchanged.

Composition adds a trailing optional arrangement=null; positional old constructors
and JSON fields retain old semantics. Missing optional song field stays procedural.
StoredComposition and Android CompositionCodec encode legacy fields in the same
existing code path/order; no empty/null song field is added to legacy saves.
Room remains version1 with no table migration or destructive fallback. Saves of a
Song freeze the full bounded versioned score, so future catalog edits do not mutate
a user copy. Native tests change BPM/instrument/pattern/palette, Save/Reopen,
Save as New with different ID, and recreate ViewModel from SavedStateHandle.

Malformed score/schema throws. Opening a damaged saved row shows the recoverable
open-error and retains the row; corrupt process draft data is retained under
unreadableEditor with an explicit recovery message. No silent conversion to a
Template, unrelated score or procedural fallback. Unknown favorite IDs are filtered
without touching creations. DataStore versioned favorite toggle/restart is tested.

The three current owner rows are protected by ID plus full-row SHA256 digest
(title/timestamps/schema/JSON included). OWNER_DATA_BEFORE/AFTER evidence retains
only digests, never private DB content. Baseline count stayed three after native
save/copy tests; only the UUIDs created by that specific run were removed. No
uninstall, clear-data, database replacement, AVD reset or prior-QA-row deletion.
Owner rows are not deliberately re-saved, because that would update their timestamps.
Compatibility is tested by decoding/re-encoding content and read-only row comparison.
Real UI storage testing creates two named03A_QA copies, reopens/plays, renames and
deletes those copies only; final count returns to the original three. Deletion
requires an exact matching QA title in the confirmation dialog.

All24 prior JVM tests remain green. Legacy synth gain/crossing/sample recipes are
unchanged in null-score mode; the extra gate factor is exactly1. Independent historical
20-program WAV hashes are compared in final validation. Real native legacy MP415s
has both tracks,450 moving frames and correlated source AAC. Existing WAV exact
durations/header/sample-rate/final fade, unsaved exports, shared gate/cancellation
and pending publication code remain. No permission or dependency is added.

Earlier02A6/6 owner acceptance is the supplied baseline;02B owner only confirmed
a3s sample. New phase native evidence does not complete full02B15/30/60/120 owner
UAT. New full Song60/120 exports and re-execution of every SAF/provider/rotation/share
edge are NOT RUN here; prior02A/02B results remain historical evidence. Full physical
device and long-duration owner review remains required.
