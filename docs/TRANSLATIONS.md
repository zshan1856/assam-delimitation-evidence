# Translations of the citizen map

The citizen map (`site/citizen.html`) can be shown in English, Assamese, Bengali and Hindi.
All text lives in one file: `site/i18n.js`.

**Status: the Assamese, Bengali and Hindi texts are drafts written without a native review.**
Please correct them. The easiest way is to open `site/i18n.js`, edit the text for your language and send a pull request, or just list the corrections in the "Feedback wanted" issue.

Rules for the translators:
- English (`en`) is the reference. Keep every `{name}` marker exactly as written; the page fills in the value.
- Keep `<b>...</b>` where it is; it marks bold text.
- Seat and district names stay as the Election Commission spells them (English). Numbers stay in Latin digits.
- "Counted" means taken straight from the Commission's papers or the census. "Estimate" means modelled. Keep that difference clear in your language.
- Mother tongue is the language a person spoke first as a child. It is not ethnicity or religion. Please keep that sentence plain.
- No verdicts: the page shows indicators and evidence, not intent.
