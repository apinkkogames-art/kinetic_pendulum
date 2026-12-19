# Storage, ownership, lifecycle and cancellation

Application-owned WavExportController provides one ExportGate and one IO scope.
MainActivity/ViewModel/Compose recreation attaches to the same StateFlow/job.
No UI-thread synthesis/storage verification, Room write, worker-per-block or queue.
Filename validation disables invalid/blank/overlong names. Sanitized proposed title
+ random collision suffix + `.wav` avoids overwriting; actual provider display name
is queried and shown. No broad storage/microphone/network/notification permission
or always-running service is added. minSdk29/toolchain remain pinned.

## Primary MediaStore transaction

Insert a NEW owned MediaStore.Audio row on external_primary with MIME audio/wav,
RELATIVE_PATH Music/Kinetic Music/ and IS_PENDING1. Persist its content URI in a
durable SharedPreferences set on IO before streaming. Open via ContentResolver,
write the correct header and bounded PCM blocks, flush and close, then reopen to
compare all header bytes, total bytes and streaming SHA-256. Read actual filename/
relative path. A compare-and-set commit boundary accepts either cancellation or
publication; a tap arriving after publication commits does not undo a finished file.
Clear pending, query IS_PENDING0, then show Success. POCO MediaStore normalizes MIME
to audio/x-wav; real external playback/chooser accept it. User-facing format is WAV.

Cancellation/failure closes the stream and deletes only the URI inserted by this
request. No previous export is overwritten/deleted. Cleanup failure is reported and
the pending journal entry retained for recovery. Multiple failed entries cannot
overwrite one another in the set. A journal-clear failure after success is safe:
recovery sees a published row and never deletes it.

On initialization, only journaled MediaStore URIs whose IS_PENDING is1 AND
OWNER_PACKAGE_NAME equals this package are deleted. Published rows are preserved.
The narrow OS-death window between insert and durable journal commit can leave an
untracked pending row until platform expiry; do not claim arbitrary crash-atomicity.
Actual process-death QA after journal persistence is separate evidence.

## Lifecycle/transport

State: Ready → Picking(optional) → Rendering → Saving → Success, Error or Cancelled.
Frames determine progress, not a timer. Finalized metadata remain in memory until
Done/Export another. No export history/Room schema change is introduced.

Foreground-only: Activity.onStop cancels unless isChangingConfigurations. Actual
rotation keeps the same pending URI/job; no duplicate work or automatic restart.
An extremely brief Home/return can abort the Android stop transition; lifecycle QA
waits for the settled Home transition. Cancelled UI explains actual background stop.
OS process death cannot execute finally; next controller initialization recovers
owned pending media and reports interruption. No background-continuation promise.

The pause policy is disclosed before confirmation. After acquiring the gate,
ViewModel invokes existing AudioEngine.pause, retaining position and composition.
User taps Resume afterward. Cancellation/error also leaves playback deliberately
paused; no silent reset/restart. The covered GL surface is detached during the
final opaque export dialog and recreated on dismissal at the same engine phase.
Source renderer/music phase are unchanged. This addresses static text disappearing
on later animated frames of the translucent-window candidate; see the motion ADR.

## Secondary system document route

ActivityResultContracts.CreateDocument(audio/wav) proposes a unique name. Snapshot
is frozen when this route is confirmed, before the picker. Picker cancellation
returns to the same name/duration; it renders nothing and releases the gate.
Returned URI uses the SAME renderer/header/checksum verification. Success shows
actual filename and chosen-document category; no false Music-folder claim.
System ACTION_CREATE_DOCUMENT resolves name collisions rather than overwriting.

SAF has no MediaStore-style atomic pending flag: selected documents may be visible
while writing. Cooperative cancellation/error calls DocumentsContract.deleteDocument
on only the newly created returned URI. If the provider cannot delete, UI explicitly
warns about the incomplete selected file and never shows Success. Abrupt OS death
while streaming SAF can leave an incomplete document, requiring manual removal.
No universal cloud-provider/offline/delete guarantee is claimed. A picker result
arriving after process death without its snapshot is cleaned/cancelled, never
rendered using a default composition. This last orphan-result safeguard is a final
scoped fix; separate from the earlier two-template candidate evidence.

## Open/share and sources

ACTION_VIEW and ACTION_SEND use the final content URI, audio/wav MIME, ClipData,
EXTRA_STREAM for Send and FLAG_GRANT_READ_URI_PERMISSION. Missing player/security
errors show resource-backed actionable messages. No file:// URI or private-cache
file is called an export. Share chooser is tested by opening then cancelling;
no recipient/message is sent.

Implementation references checked: [Android shared media](https://developer.android.com/training/data-storage/shared/media)
and [system document creation](https://developer.android.com/training/data-storage/shared/documents-files).
The former documents owned media/pending publication without broad storage access;
the latter explains user-selected document access and collision behavior.
