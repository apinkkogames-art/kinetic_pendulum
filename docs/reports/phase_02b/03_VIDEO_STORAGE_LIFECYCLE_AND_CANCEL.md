# Video storage, lifecycle and cancellation

One application-owned ExportGate is injected into WavExportController and
Mp4ExportController. The gate rejects a second format/job with no queue or implicit
replacement. WAV retains its state, storage, picker, verification and cancellation;
its only controller change is gate injection. Native setup switches WAV/MP4 through
two real options. The opaque export dialog suspends covered live GL and pauses
playback at its current position before rendering. Playback never auto-resumes.

MP4 freezes current Composition, filename and duration after gate acquisition.
Unsaved edits need no Room save. Neither export title nor media filename renames a
composition. No database, entity, codec, schema, migration, DataStore or app ID change.
Sanitize filename with existing rules and add a random collision suffix plus `.mp4`.
Each request inserts a new MediaStore.Video external_primary row, `video/mp4`,
`Movies/Kinetic Music/`, IS_PENDING=1. A seekable `rw` ParcelFileDescriptor is checked
using lseek before MediaMuxer writes to it. Nonseekable providers fail safely; video
SAF is not exposed. Broad storage/media/capture/network/service permissions are absent.

Durable SharedPreferences journal stores only newly inserted URI(s). Recovery accepts
only `/external_primary/video/media/` URIs, checks OWNER_PACKAGE_NAME and IS_PENDING=1,
and deletes only matching owned pending rows. Published rows and WAV exports survive.
No scan/delete of unrelated MediaStore rows, owner creations or historic exports.
The insert-before-journal OS-death gap may leave a row until Android expiry; this
is documented rather than described as a crash-atomic transaction.

Render progress reports processed video frames and queued PCM sample frames; the
display is capped at 99%. EOS/finalization and readback/publication are separate.
Success/100% exists only after verification and publication. Lottie is visual
feedback and does not determine progress. Result size/duration come from the file.

Cancel races use OPEN → CANCELLED or OPEN → COMMITTING atomic transitions. Cancel
before commit stops both codec pipelines, releases EGL/GL/muxer/FDs, and removes only
the request's incomplete URI. Cleanup failures retain the journal and show a warning.
Verification precedes commit. Once publication succeeds, even a failed publication
readback or late Cancel cannot delete that published file. Pending cleanup is retried
on the next app open; an error never masquerades as success. Retry keeps selected
duration/name/snapshot controls and acquires the gate again.

Controllers are app-owned StateFlows. Rotation/configuration recreation attaches
to the same job. MainActivity.onStop cancels both formats except during configuration
changes. Home, screen-off and background do not promise continued export. A settled
background transition is necessary for a reliable lifecycle test. OS death cannot
run finally; next launch performs journal recovery. There is no foreground service,
notification, persistent queue, automatic retry or background-completion claim.

Play/Open and Share use content URIs, video/mp4, ClipData and read grants. External
viewer absence/security failures are localized. Sharesheet tests open the chooser
without sending a message or sharing to another person. No test changes system volume.
