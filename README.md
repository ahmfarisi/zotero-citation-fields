# Zotero Citation Fields

**English** | [Bahasa Indonesia](README.id.md)

[![Release](https://img.shields.io/github/v/release/ahmfarisi/zotero-citation-fields)](https://github.com/ahmfarisi/zotero-citation-fields/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Claude skill](https://img.shields.io/badge/Claude-skill-D97757)](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
[![Zotero 7](https://img.shields.io/badge/Zotero-7-CC2936)](https://www.zotero.org)

A Claude skill that connects the citations you typed by hand in a Word file to your Zotero library.

Say your manuscript has citations like [1] and [2] that you typed yourself. After this skill runs, each one works as if you had inserted it with Zotero's Add/Edit Citation button. You click Refresh in Word, and Zotero formats your citations and reference list from then on.

![Before: citation [1] typed as plain text. After: [1] is a Zotero field linked to your library.](docs/images/before-after.png)

## When it helps

- A co-author typed the citations by hand.
- You want to switch citation styles without retyping anything.
- A journal asks you to use a reference manager.

## How it works

You give Claude your Word file and ask it to convert the citations. Claude then:

1. makes a copy, so your original file stays untouched;
2. finds the DOI of each reference;
3. adds missing references to your Zotero library;
4. fixes mistakes in the Zotero data, such as author names, journal names and dates, because Zotero builds the reference list from that data;
5. turns each citation in the copy into a Zotero citation;
6. checks that the text of the copy still matches the original.

You open the copy in Word and click **Zotero > Refresh**.

## What it supports

- Numbered citations in square brackets, like [1] (IEEE), or in parentheses, like (1) (Vancouver). The script also reads groups and ranges such as [1]–[3] and (1,3).
- Reference lists under a heading such as REFERENCES, BIBLIOGRAPHY or DAFTAR PUSTAKA. You can set a different heading.
- Locked Word templates, such as grant application forms.

It does not handle author-year citations such as (Smith, 2020), superscript numbers, or citations inside footnotes yet.

## What you need

- Claude with code execution turned on: the Claude app or Claude Code.
- Zotero 7 on your computer, with the Zotero plugin for Word.
- [zotero-mcp](https://github.com/54yyyu/zotero-mcp), a free connector that lets Claude read and edit your Zotero library. Give it an API key with write access, so Claude can add and fix references. A read-only key also works, but then you fix the reference data in Zotero yourself.

## Install the skill

**Claude app**

1. Download `zotero-citation-fields.zip` from the [latest release](https://github.com/ahmfarisi/zotero-citation-fields/releases/latest).
2. In Claude, open **Customize > Skills**. Click **+**, then **+ Create skill > Upload a skill**, and pick the ZIP file.
3. Turn on code execution if it is off. Anthropic explains how in [Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

**Claude Code**

```bash
git clone https://github.com/ahmfarisi/zotero-citation-fields.git
cp -r zotero-citation-fields/skill/zotero-citation-fields ~/.claude/skills/
```

## Connect Zotero to Claude

1. Install zotero-mcp and connect it to Claude Desktop or Claude Code. Follow [the zotero-mcp guide](https://github.com/54yyyu/zotero-mcp).
2. Create an API key at [zotero.org/settings/keys](https://www.zotero.org/settings/keys). Tick **Allow library access** and **Allow write access**. The same page shows your user ID.
3. Keep Zotero open while Claude works.

For step-by-step help, use the [zotero-mcp-setup](https://github.com/ehawkin/zotero-mcp-setup) installer and Lorenzo Fiorio's guide [Connect and integrate your local Zotero library with Claude Cowork](https://effortlessacademic.com/connect-and-integrate-your-local-zotero-library-with-claude-cowork/). His guide uses a read-only key. Pick write access instead if you want Claude to fix your reference data.

Keep your API key to yourself. Each person makes their own.

## Use it

Give Claude your file and ask, for example:

> Convert the citations in manuscript.docx to Zotero citations. The style is IEEE. Put the references in a Zotero collection called "Paper A".

When Claude sends back the copy, open it in Word, go to the **Zotero** tab, click **Refresh**, and save.

To check one citation, click inside it and choose **Zotero > Add/Edit Citation**. If Zotero opens the reference, the conversion worked.

## Run the script yourself

You can run the conversion script without Claude if you already know the Zotero item key of each reference.

```bash
pip install lxml
S=skill/zotero-citation-fields/scripts/zotero_fieldify.py

# Citations like [1]
python3 $S examples/sample-ieee.docx examples/refs.example.json out-ieee.docx

# Citations like (1)
python3 $S examples/sample-vancouver.docx examples/refs.example.json out-vancouver.docx \
  --cite paren --style http://www.zotero.org/styles/nlm-citation-sequence
```

The file `refs.json` tells the script which Zotero item belongs to each reference number. See [`examples/refs.example.json`](examples/refs.example.json). Its item keys are made up, so replace them with keys from your own library before you click Refresh.

| Option | What it does |
|---|---|
| `--style` | Sets the citation style. IEEE is the default. For Vancouver, use `http://www.zotero.org/styles/nlm-citation-sequence`. |
| `--cite paren` | Reads citations in parentheses, like (1). The default reads square brackets, like [1]. |
| `--heading` | Sets the heading of your reference list if the script does not find it. |

Run the script with `-h` to see every option.

## Common problems

**A citation does not turn gray when I click it.** Gray shading depends on a Word setting. Check the citation with Add/Edit Citation instead.

**Journal names come out abbreviated differently from what I set.** Zotero's option "Use MEDLINE journal abbreviations" replaces your abbreviations. The script turns it off. If you change this option inside the Word file while Zotero is open, quit Zotero and open it again.

**Bold or italic text in my reference list disappeared.** Zotero rebuilds the list on every Refresh. Add manual formatting last, after **Zotero > Unlink Citations**.

## Credits

- [zotero-mcp](https://github.com/54yyyu/zotero-mcp) by 54yyyu (MIT License). This skill depends on it to read and edit Zotero libraries. The repository contains none of its code.
- [zotero-mcp-setup](https://github.com/ehawkin/zotero-mcp-setup) by ehawkin, an installer and guide for zotero-mcp.
- Lorenzo Fiorio, [Connect and integrate your local Zotero library with Claude Cowork](https://effortlessacademic.com/connect-and-integrate-your-local-zotero-library-with-claude-cowork/), Effortless Academic.
- [Zotero](https://www.zotero.org) and its Word plugin. The skill writes citations in the format the plugin uses.
- [citeproc-js](https://github.com/Juris-M/citeproc-js) and the [Citation Style Language](https://citationstyles.org) styles (CC BY-SA 3.0), for previewing reference lists. Neither ships with this repository.
- [lxml](https://lxml.de).

This project has no ties to Zotero, the Corporation for Digital Scholarship or Anthropic.

## License

[MIT](LICENSE) © 2026 Ahmad Farisi

## Author

Ahmad Farisi, Universitas Multi Data Palembang, Indonesia. I built this skill while preparing grant proposals and journal articles. Questions, bug reports and improvements are welcome through GitHub issues and pull requests. To cite this repository, use [CITATION.cff](CITATION.cff).
