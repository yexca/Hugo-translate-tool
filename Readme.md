# Blog Translate Tool

A translation toolkit for multilingual static blogs.

The repository currently contains two versions:

- [Actions version](./actions/README.md): GitHub Actions workflow with hash
  tracking, provider fallback, translated commits, and optional Hugo deployment.
- [Python version](./main.py): legacy local Gemini-based translator.

For new setups, the Actions version is recommended. The Python version is kept
as a simple local translator.

## Supported Blog Structure

The tool is designed for blogs that organize multilingual content by language
directory. The language names and directories are configurable.

Default Actions configuration:

```text
source language: zh-cn
target languages: zh-tw, en, ja
source files: content/zh-cn/posts/**/*.md
target dirs:
  content/zh-tw
  content/en-us
  content/ja-jp
```

Default example layout:

```text
content/
  zh-cn/
    posts/**/*.md
  zh-tw/
    posts/**/*.md
  en-us/
    posts/**/*.md
  ja-jp/
    posts/**/*.md
```

This is only the default. You can translate from and to other languages, or use
different content roots, as long as each locale can be mapped to a directory.

Examples of supported layouts after configuration:

```text
content/
  zh/
  en/
  ja/
```

```text
src/content/
  original/
  english/
  japanese/
```

```text
site/
  content/
    posts/
      zh-cn/
      en/
```

For the Actions version, these are controlled by:

```text
translation/translate.config.json
```

Key fields:

- `baseLocale`: the source locale key.
- `locales.*.contentDir`: directory for each locale.
- `targetLocales`: locales to generate.
- `sourceGlobs`: Markdown files to translate, relative to the source locale
  directory.
- `excludeGlobs`: Markdown files to skip, relative to the source locale
  directory.
- `manifestPath`: source hash manifest path.

If you change the translation input paths, also update the workflow path filters
described in [actions/README.md](./actions/README.md).

For Hugo users: avoid putting this tool's config in a repository-root `i18n/`
directory. Hugo treats root `i18n/*` files as localization bundles.

## Actions Version

Use the Actions version when you want automatic translation in GitHub Actions,
provider fallback, and hash-based incremental translation. It re-translates
content when the source Markdown or `promptVersion` changes.

You can protect an individual target translation by adding
`translationLocked: true` to that file's YAML front matter. The Actions script
records it as protected and skips translation and file writes until the field
is removed or set to `false`; the next run then refreshes the target once.

Start here:

[actions/README.md](./actions/README.md)

## Python Version

`main.py` is the legacy local translator. It scans `content/zh-cn`, skips
target files that already exist, and writes translated Markdown files into the
configured target language folders. It does not use the Actions version's hash
manifest or provider fallback.

### Install

Requires Python 3.9+:

```bash
pip install -q -U google-genai
```

### Configure

Open `main.py` and set:

```python
GOOGLE_API_KEY = "SET_YOUR_API_KEY"
MODEL = "gemini-3.5-flash"
```

Then edit `TARGET_LANGS` if you want different target folders, language names,
style guides, or notice text.

### Run

Place `main.py` in your blog root next to `content/`, then run:

```bash
python main.py
```

## Warning

AI translation can introduce formatting errors, inaccurate terms, or
hallucinated text. Always preview your site locally before publishing important
content.
