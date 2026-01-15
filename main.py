import time
import sys
from google import genai
from pathlib import Path

# API KEY
GOOGLE_API_KEY = "SET_YOUR_API_KEY"
MODEL = "gemini-3-flash-preview"
SLEEP_TIME = 2

# 目录结构配置
BASE_DIR = Path(__file__).resolve().parent
CONTENT_DIR = BASE_DIR / "content"
SOURCE_DIR = CONTENT_DIR / "zh-cn"

client = genai.Client(api_key=GOOGLE_API_KEY)

# 目标语言映射：文件夹名 -> 语言提示词
TARGET_LANGS = {
    "en-us": {
        "name": "English (US)",
        "style": "Use a 'simple geek' style. Keep sentences concise, direct, and technical but accessible. Avoid overly academic or flowery words. Like a developer talking to another developer.",
        "notify": "\{\{< notice >}} This article was translated by model {{< /notice >}}"
    },
    "ja-jp": {
        "name": "Japanese",
        "style": "Use a friendly, intimate tone (Tameguchi/Plain form). Do not use Desu/Masu (Keigo). Write as if talking to a close friend. Natural and casual.",
        "notify": "\{\{< notice >}} この記事は model によって翻訳されました {{< /notice >}}"
    },
    "zh-tw": {
        "name": "Traditional Chinese (Taiwan)",
        "style": "Use authentic Taiwan localization (Taiwan Mandarin usage). Use terms like '軟體' for software, '程式' for program, '伺服器' for server, '硬碟' for disk, etc. Avoid Mainland Chinese vocabulary.",
        "notify": "\{\{< notice >}} 本文由 model 翻譯 {{< /notice >}}"
    }
}

def translate_content(content, target_config):
    """
    调用 Gemini 翻译内容。
    使用专门的 Prompt 保护 Markdown 格式和 Front Matter。
    """

    target_lang = target_config["name"]
    style_guide = target_config["style"]
    notify = target_config["notify"].replace("model", MODEL)

    prompt = f"""
    You are a professional technical translator acting as a blog author.
    Please translate the following Markdown content from Simplified Chinese to {target_lang}.

    [STYLE GUIDE]
    {style_guide}

    [IMPORTANT RULES]
    1. Keep the YAML Front Matter (the metadata between --- at the top) intact.
    2. ONLY translate the values of 'title', 'description', 'categories', 'tags' and the main article body.
    3. DO NOT translate technical keys like 'date', 'slug', 'draft', 'tags', 'categories', or image paths.
    4. Maintain all Markdown syntax (links, bolding, code blocks) exactly as is.
    5. Add notify before main article body, notify: {notify}
    6. Do not change Hugo shortcodes.
    7. Do not output any explanation, just the translated file content.

    [Content to translate]
    {content}
    """

    try:
        response = client.models.generate_content(
            model = MODEL,
            contents = prompt
        )
        return response.text
    except Exception as e:
        print(f"    [Error] Gemini API Error: {e}")
        return None

def main():
    for src_file in SOURCE_DIR.rglob("*.md"):
        # 取出相对路径
        rel_path = src_file.relative_to(SOURCE_DIR)
        print(f"Checking: {rel_path}")

        # 尝试读取源语言文件
        try:
            src_content = src_file.read_text(encoding="utf-8")
        except Exception as e:
            print(f"    [Error] Could not read file: {e}")
            continue
        
        # 进行翻译
        for lang_folder, config in TARGET_LANGS.items():
            # 目标路径和文件
            dest_dir = CONTENT_DIR / lang_folder
            dest_file = dest_dir / rel_path

            # 判断目标语言文件存在则不翻译
            if dest_file.exists():
                continue
            
            print(f"    -> Translating to {lang_folder} ({config['name']})...")

            translated_text = translate_content(src_content, config)

            # 翻译成功
            if translated_text:
                dest_file.parent.mkdir(parents=True, exist_ok=True)
                dest_file.write_text(translated_text, encoding="utf-8")
                print(f"    -> Saved.")
                print(f"    -> Sleep {SLEEP_TIME} seconds.")
                # 休眠
                time.sleep(SLEEP_TIME)
            else:
                print(f"    -> Failed.")
                print(f"    -> Please check API key.")
                sys.exit(1)

if __name__ == "__main__":
    main()