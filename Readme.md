# Blog Translate Tool

A Python tool to automate Hugo blog post translation using Google's Gemini API.

It scans your Chinese content (`zh-cn`) and automatically generates translated versions in other languages while preserving Markdown formatting and Front Matter.

## Features

- **Context-Aware Translation**: Keeps Front Matter (YAML) and Markdown syntax intact.
- **Style Customization**:
  - 🇺🇸 **English**: Simple "geek" style.
  - 🇯🇵 **Japanese**: Friendly, casual tone (Plain form).
  - 🇹🇼 **Traditional Chinese**: Authentic Taiwan localization.
- **Incremental Build**: Skips files that have already been translated.

## Quick Start

### 1. Installation

Requires Python 3.9+. Install dependencies:

```bash
pip install -q -U google-genai
```

### 2. Configuration

Open `main.py` and configure your settings:

1. **API Key**: Set your `GOOGLE_API_KEY`.
2. **Target Languages**: Modify the `TARGET_LANGS` dictionary to adjust styles or add new languages.

### 3. Usage

Place the script in your Hugo blog's root directory (next to the `content/` folder) and run:

```bash
python main.py
```

The script will generate translated files in their respective language directories (e.g., `content/en-us/`, `content/ja-jp/`).
