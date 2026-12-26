# Website translations

English pages in `docs/` are the source. Each language lives in `i18n/<code>.json`, a list of
translated strings in the same order as `i18n/en.json`.

After editing any English page or translation, rebuild:

    python3 i18n/build.py

This regenerates `i18n/en.json`, every `docs/<code>/` folder and `docs/sitemap.xml`.
New or changed English text is appended to the end of `en.json`; append its translation to
the end of every language file (the build stops and tells you if a file is out of step).

Language choice: first visit to an English page redirects to the visitor's phone/browser
language when we have it; the footer switcher overrides and remembers the choice.

## Pages in some languages only
`LIMITED` in `build.py` lists pages offered in a subset of languages (currently the Asia
landing pages `/free-dating-app/` and `/safe-dating/` in en, zh, ja, vi, th). Their hreflang,
sitemap entries, footer links and language switcher only include those languages; switching
to another language goes to that language's homepage. To add a language to them, translate
the page's strings and add the code to `ASIA` (or the page's list).

## Traditional Chinese
`zh-hant.json` is generated from `zh.json` by `zh_hant.py` (Taiwan wording, then character
conversion) every time the build runs. Edit Simplified Chinese, not `zh-hant.json`. For a
Traditional-only word, use the phrase list `PH` in `zh_hant.py`. For a whole sentence that needs
Taiwan-specific wording, add it to `zh-hant-overrides.json`, keyed by its Simplified Chinese text.

## Homepage titles
`HOME_TITLE` in `build.py` sets each language's homepage `<title>` and the app's `alternateName` in the
structured data. English and Thai match the store app names; keep them in step when the store name changes.

## Google Play buttons
Play buttons carry an install referrer so Play Console can show store traffic from the website (store listing
report, filter by UTM source `meetbundle.com`). The UTM campaign is the page: `home`, `free-dating-app` or
`safe-dating`. It is the same in every language on purpose: Play Console groups low-volume values under "Other",
and already breaks results down by country and language. Copy the whole link when adding a button, and give a new
page its own campaign. Structured data and `llms.txt` keep the plain store link.

## llms.txt
`docs/llms.txt` is a hand-written plain-language summary for AI assistants. It isn't built: update it
when a fact it states changes (price, age rule, safety features, pages).
