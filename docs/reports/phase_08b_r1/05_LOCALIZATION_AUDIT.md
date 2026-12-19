# Localization audit

Declared locales: en, de-DE, fr-FR, es-ES, pt-BR, ja-JP, ko-KR, zh-Hant. Android's generic-language plus regional override resolution is preserved. Inventory scans ALL XML string/plural/array keys and Kotlin Compose/semantics/Canvas text paths. Effective fallback is recorded rather than silently counted as a translated definition.

|Locale|Effective keys|Missing translatable|Format mismatches|
|---|---:|---:|---:|
|en|675/675|0|0|
|de-DE|675/675|0|0|
|fr-FR|675/675|0|0|
|es-ES|675/675|0|0|
|pt-BR|675/675|0|0|
|ja-JP|675/675|0|0|
|ko-KR|675/675|0|0|
|zh-Hant|675/675|0|0|

LOCALIZATION_COVERAGE.csv has every key and explicit nontranslatable/identical-English review classifications. Plural placeholder comparison checks each localized plural form against the default other form; differing grammatical form counts are valid. 35 nontranslatable keys include branding, note names/notation and dormant planned labels. No RTL language is declared. XML linking/lint validate escaping and resource syntax.

KOTLIN_VISIBLE_TEXT_REVIEW.csv contains 38 literal/interpolated rendering paths, not that many untranslated English sentences. These include numeric musical notation, user titles, original song/preset/section names, SDK ad content and glyphs. Hand enum/program captions, Face neutral/BASE captions and custom instrument selection were corrected. Remaining original names, musical genres/section notation and third-party license bodies are documented exemptions; identical values also require language review. No claim of zero English-shaped musical terms or 100% professionally proofread copy.

All eight locales were actually switched through the app locale framework on the POCO, including Home, Songs, Hand/Face hubs, Settings/Privacy, Composer and export options. The previous app language was restored. 360/393dp and 1.0/1.3 font cases use test-only Compose constraints on the physical phone, not altered global density/font settings. Result playback/export verification is measured in English; every result variant in every locale is not claimed tested. Translations remain engineering drafts pending native-speaker review.
