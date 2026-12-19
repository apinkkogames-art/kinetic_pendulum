# 07 — Data Model, Offline Storage, Android Permissions & Privacy

## Entities (proposed Room schema)
### `CompositionEntity`
- `id: UUID`, `schemaVersion: Int`, `name: String`, `createdAt`, `updatedAt`, `sourceTemplateId?: String`, `draft: Boolean`
- `ballsCount: Int`, `baseBpm: Double`, `deltaX: Double`, `rootMidi: Int`, `scaleId`, `instrumentId`, `patternId`, `paletteId`, `phaseSeed`, `rendererConfigJson: String`, `thumbnailUri?: String`
- `lastOpenedAt`, `favorite`, `version`, `checksum` (optional); avoid storing full raw audio in Room.

### `TemplateEntity` / catalog
- Bundled immutable JSON resources containing stable `templateId`, category, relative thumbnail ref, compatible schema and composition payload.
- Duplicate to user `CompositionEntity` when edited. Template content not auto-overwritten.

### `ExportRecordEntity`
- `id`, `compositionId`, `snapshotHash`, `createdAt`, `kind: AUDIO|VIDEO|HAND_VIDEO`, `mime`, `uri`, `durationMs`, `width`, `height`, `fps`, `bytes`, `status`, `errorCode?`.
- A successful export is added to history only after open/read verification; delete-on-cancel policy is unambiguous.

### `HandRecordingEntity` (P2)
- `id`, `createdAt`, `title`, `mediaUri`, `durationMs`, `handMode`, `key`, `tone`, `status`, `thumbnailUri`.
- **Do not store camera frames, tracked landmarks, or biometric-like features by default**. Recording only on user action.

### `UserPreferences`
- onboardingComplete, languageTag, audioVolume, reducedMotion, lowPowerMode, rendererQuality, safeExportProfile, lastVisited, privacyOptionsEntryPointAvailable, optional analytics opt-in flags. Do not mirror UMP decision values as custom source-of-truth.

## Storage partitioning
- Room: composition metadata, export history & migrations; WAL + transactions.
- DataStore: small user preferences; versioned.
- App-private files/cache: sample caches, export staging, thumbnails, recovery files; all bounded retention.
- MediaStore: published video/audio using `IS_PENDING` semantics when API supports; use `RELATIVE_PATH`; verify no partial file visible.
- ShareSheet: `content://` URI with temporary grants, never `file://` private paths.
- Backup/restore: owner decision — export user presets as small original JSON with checksum, not arbitrary user imports until schema hardened.

## Example versioned Composition JSON structure (design illustration only)
```json
{
  "schemaVersion": 1,
  "id": "local-uuid",
  "name": "Wave Study",
  "music": {"balls": 12, "baseBpm": 90.0, "deltaDenominator": 12.0,
            "rootMidi": 60, "scaleId": "major", "instrumentId": "piano"},
  "visual": {"patternId": "wave", "paletteId": "aqua-violet", "seed": 7,
             "reduceMotion": false},
  "createdAt": "2026-11-11T00:00:00Z"
}
```
No user tokens, analytics IDs, secret config or competitor assets in preset payload.

## Android permissions — least privilege
| Requirement | P1 | P2 | Justification |
|---|---|---|---|
| `INTERNET` / `ACCESS_NETWORK_STATE` | Optional only if ads/legal URLs/analytics integrated | Ads + updates | No required network for play/save/export |
| `CAMERA` | **NO** | Yes, explicit first Hand Music action | On-device optional gesture tracking |
| `RECORD_AUDIO` | NO | Only if final Hand Music capture requires microphone audio; prefer synthesized audio track | Don't ask unless needed |
| `POST_NOTIFICATIONS` | No for standard P1 | Ask contextually if long-running foreground export/notification needed | No startup nag |
| Media read permission | NO by default | Only for user-select imports, via picker where possible | Save via MediaStore doesn't require broad read |
| `AD_ID` | NO if no ads yet | Only if ad SDK requires and policy permits | Region/consent review |
| Foreground service | Not default | Conditional long export/recording | Must comply with current OS policies |
| Storage broad read/write | NO | NO | Scoped storage/SAF |

## Offline & privacy guarantees
- New creations, templates and every P1 audio/video render remain functional in airplane mode.
- App has no compulsory account; do not upload projects, camera frames or audio to remote services.
- Camera live images are used only when P2 Hand Music activity is visible and permission granted; Stop or Back releases camera & ML pipeline and displays status.
- Ad consent is not a blocker for offline rendering; failed consent ad load should not force a network prompt.
- Sensitive data stays off analytics: project names, melodies, recordings, raw gestures, camera images, file paths must not be events.

## Migration & corruption policies
- SchemaVersion increasing, Room migration tests from all released versions.
- Unknown future visualPatternId degrades gracefully to safe simple preview, preserves original data for future migration.
- App-private staging cleanup on launch after process death using TTL; no deletion of owner exports.
- Reset app settings does not delete My Creations, unless user confirms a separate destructive action.

## Security/architecture review before release
- Permission prompts just-in-time with rationale.
- Ad consent current per launch and privacy options in Settings where required.
- Ensure export URI grants are scope-limited and expire appropriately.
- No API keys or ad unit identifiers from competitor used.
- Privacy policy and Play Data Safety form must match actual SDK behavior, including SDK auto-initialization and opt-out choices.
