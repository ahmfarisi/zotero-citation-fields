---
name: zotero-citation-fields
description: Convert plain-text numbered citations ([1] or (1)) and the numbered reference list in a Word .docx manuscript into live Zotero fields linked to the user's Zotero library, ready for Zotero > Refresh in Word. Use when someone wants a manuscript's citations to "come from Zotero" (IEEE, Vancouver/NLM or another numeric style). Also for requests in Indonesian such as "ubah sitasi naskah jadi field Zotero".
---

# Manuscript citations to Zotero fields

Use this skill when the user has a .docx manuscript (an IEEE-style journal article, a Vancouver/NLM-style grant proposal, or any numeric style) whose citations are still plain text, and wants them to work as real Zotero citations: each citation becomes a `ZOTERO_ITEM CSL_CITATION` field and the reference list becomes a `ZOTERO_BIBL` field. After that the user only needs Zotero > Refresh in Word.

Reply in the user's language.

## Requirements
- **Zotero desktop is running** and connected to Claude through a Zotero MCP server with write access (for example [zotero-mcp](https://github.com/54yyyu/zotero-mcp) with a Zotero web API key that allows writing). The steps below use `zotero_add_by_doi`, `zotero_get_item_metadata`, `zotero_update_item` and `zotero_batch_update_extra`. If the tool names differ, use the equivalents. If no write tool is available, ask the user to fix metadata in Zotero by hand.
- **The Zotero Word plugin** is installed on the user's computer.
- **Python 3 and lxml** (`pip install lxml`) for `scripts/zotero_fieldify.py`. Node.js (optional) for the preview script `scripts/render_bib.js`. LibreOffice and `pdftotext` (optional) for verification.
- **Manuscript format**: numbered citations `[n]` (IEEE, the script default) or `(n)` (Vancouver/NLM, use `--cite paren`). A numbered reference list (`[n]` or `n.`) under a heading such as REFERENCES, BIBLIOGRAPHY, DAFTAR PUSTAKA or REFERENSI (a section prefix like "H. REFERENCES" is fine). For other headings pass `--heading "<regex>"`.
- **Library ID**: call `zotero_get_item_metadata(item_key=<any item>, format='json')` and read `library.type` and `library.id`. A personal library uses `user_id`; a group library uses `group_id`.
- **Style ID**: IEEE `http://www.zotero.org/styles/ieee`; Vancouver/NLM `http://www.zotero.org/styles/nlm-citation-sequence` (there is no `vancouver` ID in the CSL repository); APA `http://www.zotero.org/styles/apa`. Zotero installs a repository style on its own at Refresh.

## Steps
1. **Back up the manuscript.** Never overwrite the only copy. Once the field version is ready, keep the original as "... (plain text backup).docx". If a Word lock file (`~$...`) exists, write the result under a new name and tell the user.
2. **Extract the reference list** from the manuscript (number, text, DOI). For references without a DOI, look one up (web search or Crossref). If none exists, ask the user whether to create the item by hand in Zotero.
3. **Make sure every reference is in Zotero** and in the manuscript's collection: `zotero_add_by_doi(doi=..., collections=[<collection key>], if_exists='file', attach_mode='none')`. Record the item key for each number; existing items are reused.
4. **Clean the metadata in Zotero** before converting, because Zotero decides what the citations look like after Refresh. Follow "Zotero metadata rules" below. Read each item with `format='json'` (the bibtex format hides Extra and proceedings titles).
5. **Write `refs.json`**: `{"user_id": "<library ID>", "refs": {"1": {"key": "XXXXXXXX", "csl": {CSL-JSON}}, ...}}`. Minimal `csl`: `type` (article-journal / paper-conference / software / dataset / document), `title`, `container-title`, `author` [{family, given}] or [{literal}], `issued` {date-parts}, `volume`, `issue`, `page`, `DOI`. Zotero replaces it with library data at Refresh. See `examples/refs.example.json` in the repository.
6. **Run the script**: `python3 scripts/zotero_fieldify.py manuscript.docx refs.json manuscript_zotero.docx --style <style ID> [--cite paren]`. With `--cite paren` the script prints the context of every citation: check that no list numbering such as "(1)" was converted.
7. **Preview the Refresh result** (recommended when the look of the reference list matters). Zotero's local API usually cannot render bibliographies, so use citeproc-js: copy `scripts/render_bib.js` to a work folder, run `npm install citeproc`, download the CSL file from `raw.githubusercontent.com/citation-style-language/styles/master/<id>.csl` and `locales-en-US.xml` from `citation-style-language/locales`. Build CSL-JSON from the Zotero metadata (in citation order) and pass Extra as `note`, because citeproc reads CSL lines in Extra the same way Zotero does. The rendered text can serve as the initial content of the bibliography field so that Refresh changes nothing visible.
8. **Verify**: validate the docx (the docx skill's `validate.py` if present), compare the PDF text of the converted file with the original (`diff` after `pdftotext`), check that `fldChar begin` count equals `end`, that every JSON in `instrText` parses, and, in a protected template, that every field sits inside `permStart`/`permEnd`.
9. **Format the reference list**: the script creates a `Bibliography` paragraph style from the first entry's formatting if the style does not exist. Zotero uses this style and leaves it alone (`bibliographyStyleHasBeenSet=1`). Adjust it to the journal template if needed (indent, hanging, spacing, font size).
10. **Hand over** with the steps in Word: open the manuscript, Zotero tab, Refresh, save. To confirm a citation is a field, click inside it and choose Zotero > Add/Edit Citation (it should open the item), or press Alt+F9 (Windows) / fn+Option+F9 (Mac) to show the `{ADDIN ZOTERO_ITEM ...}` code. Gray field shading does not always show: it depends on the Field shading option and is hidden under the yellow highlight of editable regions in protected templates. If Zotero reports "item not found", ask for a screenshot.
11. **Check the Refresh result**: after the user saves, read the file again, compare the reference list with the preview from step 7, and fix the metadata of any item that differs. Item URIs in the fields switch to the library's IDs and `instrText` gets split across many runs: both are signs that Refresh worked.

## Zotero metadata rules
- **Extra line order.** Zotero passes Extra to citeproc, which reads `key: value` lines from the top and stops at the first line that is not in that form. Put CSL lines (`container-title`, `container-title-short`, `medium`, `genre`, `publisher`) first and free-text notes below. `zotero_batch_update_extra` appends new lines at the end; if free text sits above them, rewrite the whole Extra with `zotero_update_item(extra=...)`.
- **Proceedings title.** Some MCP servers cannot set Proceedings Title on a conferencePaper. Use Extra `container-title: ...`.
- **Journal abbreviations.** If the Journal Abbr field cannot be set through the tools, use Extra `container-title-short: ...`. Zotero's automatic abbreviations ("Use MEDLINE journal abbreviations") override this value and often produce odd abbreviations for non-medical or non-English journals, so the script turns them off (turn them on with `--auto-abbrev`).
- **URLs.** NLM/Vancouver adds "[Internet]" and "Available from: URL" to non-journal items that have a URL. Remove doi.org URLs that duplicate the DOI (proceedings, datasets); items without a DOI keep their URL.
- **Software and datasets.** For registered software (for example a copyright registration), use Extra `medium: Computer program, Registration No. ...` so the entry shows "[Computer program, ...]" instead of "[Internet]". For datasets (for example Zenodo) use Extra `publisher: Zenodo` and `genre: Dataset`.
- **Names.** Make a mononym a single-field name (`{"creatorType": "author", "name": "..."}`). Given names from Crossref are sometimes cut short (for example "Jong" for Jong C. Park); complete them from the publisher's page. A hyphenated given name with a lowercase part ("Wen-tau") becomes the initials "W tau" in NLM; write "Wen-Tau".
- **Titles and journals.** Remove leftover Crossref markup (`<scp>AI</scp>`, `&amp;`, the U+2010 hyphen).
- **Dates.** NLM shows month and day for journal articles. Use the print year when the volume or issue appeared the year after the online date, and remove placeholder dates such as January 1.
- **Check against Crossref.** The page or article number in Zotero can be more accurate than the manuscript; tell the user when the manuscript is wrong.

## Notes
- Citations that are already fields (paragraphs containing `instrText`) are skipped, so the script is safe to run again on a mixed manuscript.
- Ranges `[3]–[5]`, `[3-5]`, `(12–14)` and mixes such as `(16,22–25)` expand into individual items inside one field.
- Protected templates (for example grant templates): the script places the bibliography field inside the editable region. The yellow highlight of editable regions is display only and does not print.
- With Track Changes on (`w:trackRevisions`, Word shows "Reviewing"), the Refresh result is recorded as revisions; the script turns it off (keep it with `--keep-track`).
- Document preferences changed directly in the file take effect only after Zotero is closed and reopened, because Zotero keeps the document session in memory. Alternative: change them through Zotero > Document Preferences.
- Manual formatting in the reference list (for example bold team names) disappears at Refresh. Options: apply it to a final copy after Unlink Citations, or use Edit Bibliography (that entry is frozen: its number no longer follows changes in citation order).
- If the manuscript is generated by a build script, it is cleaner to emit the fields at build time (citation markers become fields, bibliography content from the citeproc-js render), then still run steps 8 to 11.
- When rewriting the zip of a docx saved by Word, create a fresh `ZipInfo` per entry; reusing the original `ZipInfo` can corrupt the zip.
- Zotero titles are often in Title Case while many journals want sentence case. Offer to convert titles to sentence case in Zotero (mind proper nouns and acronyms) if the user wants.
- Journals that ask for Mendeley usually accept Zotero fields as well; mention it to the user if the editor insists on Mendeley.
