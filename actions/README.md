# Actions Version

Copy this directory's contents into the root of a static blog repository.

It provides these paths:

```text
.github/workflows/translate.yml
.github/workflows/deploy.yml
translation/translate.config.json
scripts/translate/translate.mjs
```

## Supported Layout

The Actions version is config-driven. The default configuration translates:

```text
source language: zh-cn
target languages: zh-tw, en, ja
source files: content/zh-cn/posts/**/*.md
target dirs:
  content/zh-tw
  content/en-us
  content/ja-jp
```

Default layout:

```text
content/
  zh-cn/posts/**/*.md
  zh-tw/posts/**/*.md
  en-us/posts/**/*.md
  ja-jp/posts/**/*.md
```

You can use other language keys or directories by editing:

```text
translation/translate.config.json
```

Important fields:

- `baseLocale`
- `locales.*.contentDir`
- `targetLocales`
- `sourceGlobs`
- `excludeGlobs`
- `manifestPath`

The script uses a hash manifest to skip unchanged source files. A translation is
generated again when the source Markdown or `promptVersion` changes.

### Protecting a Translation

To keep a manually edited translation from being replaced, add this field to
the translated file's YAML front matter:

```yaml
translationLocked: true
```

Put the marker in the target translation itself. On every run, the script
detects it before comparing source hashes, records the target as `protected`,
and skips both the translation request and file write. Protected targets are
reported in the normal command output. Running `--init-manifest` records those
targets as `protected` in the manifest as well.

Remove the field or set it to `false` to resume synchronization. The next run
refreshes that translation once, even if the source hash was recorded while it
was protected; later runs return to normal hash-based skipping.

The marker is a top-level YAML front matter field and must be exactly `true` or
`false`. Duplicate or invalid values stop the run with an error so a malformed
lock cannot silently trigger an overwrite.

Also update the path filters in these workflows if your translation input files
move away from the default locations:

```text
.github/workflows/translate.yml
.github/workflows/deploy.yml
```

## LLM Secret

Create a GitHub Actions secret named:

```text
LLM_TRANSLATE_CONFIG
```

Sample:

```json
{
  "providers": [
    {
      "name": "openai-main",
      "type": "openai",
      "base_url": "https://api.openai.com/v1",
      "api_key": "sk-xxx",
      "model": "gpt-4.1-mini",
      "priority": 10,
      "enabled": true
    },
    {
      "name": "gemini-fallback",
      "type": "gemini",
      "base_url": "https://generativelanguage.googleapis.com/v1beta",
      "api_key": "xxx",
      "model": "gemini-2.5-flash",
      "priority": 20,
      "enabled": true
    },
    {
      "name": "deepseek-fallback",
      "type": "openai_compatible",
      "base_url": "https://api.deepseek.com/v1",
      "api_key": "xxx",
      "model": "deepseek-chat",
      "priority": 30,
      "enabled": true
    }
  ]
}
```

Lower `priority` numbers run first. If one provider fails, the script tries the
next enabled provider.

Supported provider types:

- `openai`
- `openai_compatible`
- `deepseek`
- `gemini`

`openai`, `openai_compatible`, and `deepseek` use the OpenAI-compatible
`/chat/completions` API.

## Deployment Secret

The included deploy workflow is a Hugo + GitHub Pages example using
`peaceiris/actions-gh-pages`.

It expects this secret:

```text
PERSONAL_TOKEN
```

Before using it, edit `.github/workflows/deploy.yml`:

```yaml
external_repository: OWNER/BLOG_PAGES_REPOSITORY
```

If your blog deploys another way, replace `.github/workflows/deploy.yml` with
your own deployment workflow.

## Actions Flow

```text
translation input push
  -> Translate Content
  -> commit translated Markdown when hashes changed
  -> Translate Content success
  -> Build and Deploy Hugo Blog

theme/style/config/static push
  -> Build and Deploy Hugo Blog
```

The deploy workflow skips push deployments when files that should trigger
translation changed, then deploys after the translation workflow succeeds.

## Local Checks

From your blog repository root after copying the Actions files:

```bash
node scripts/translate/translate.mjs --init-manifest
node scripts/translate/translate.mjs --check
```
