import json
import sys
from pathlib import Path
from collections import OrderedDict
import re
from datetime import datetime

# === Constants ===
BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE_NAME = "chroma.json"
OUTPUT_FILE_NAME = "output_chroma_tokens.json"
CHANGELOG_FILE_NAME = "conversion_log.md"
SYSTEM_NAME = "chroma"
COMPONENTS = ["badge", "input"]
TYPOGRAPHY_WITH_SUBITEMS = ["compact", "h1", "h2", "h3", "h4", "h5", "h6"]
BASE_REM = 16

# token groups to process
# if we want to process the whole token group (all its children), set to {}
TOKENS_TO_PROCESS = {
    "color": {},
    "borderRadius": {},
    "borderWidth": {},
    "boxShadow": {},
    "fontSize": {},
    "fontWeight": {},
    "lineHeight": {},
    "typography": {},
    "grid": {},
    "badge" : { "borderRadius": {} },
    "input" : { "height": {} },
}

# map for token types whose names differ in tokens studio
CHROMA_TOKEN_TYPE_MAP = {
    "fontFamily": "fontFamilies",
    "fontSize": "fontSizes",
    "fontWeight": "fontWeights",
    "lineHeight": "lineHeights",
    "grid": "dimension",
    "height": "dimension",
    "url": "other",
} 

# === Helper functions ===
def log_message(message, log_list):
    """Add message to log list"""
    log_list.append(message)

def save_changelog(log_list, path):
    """Save log messages to changelog file"""
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(log_list))

def load_json_ordered(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f, object_pairs_hook=OrderedDict)

def save_json_ordered(data, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def is_inherited_token(value):
    return value[:1] == "{"

def prepend_with_system_name(value):
    if is_inherited_token(value): 
        return "{" + SYSTEM_NAME + "." + value[1:]
    else: 
        return value

def process_box_shadow(value):
    # example value of box shadow, only works for shadows formatted this way ==> 
    # "rgba(0, 0, 0, 0) 0px 0px 0px 0px, rgba(0, 0, 0, 0) 0px 0px 0px 0px, rgba(0, 0, 0, 0.05) 0px 1px 2px 0px"

    # split by comma outside of parentheses
    shadows = re.split(r', (?![^()]*\))', value)
    box_shadow_token = []
    for shadow_props in shadows:
        # split by whitepsace outside of parentheses
        properties = re.split(r'\s(?![^()]*\))', shadow_props)
        box_shadow_token.append({
            "x": properties[1],
            "y": properties[2],
            "blur": properties[3],
            "spread": properties[4],
            "color": properties[0],
            "type": "dropShadow"
        })

    return box_shadow_token

def process_font_size(value):
    # convert rem to px
    just_numbers_pattern = r'^((\d+)?(?:\.\d+)?)'
    font_size_value = re.search(just_numbers_pattern, value)
    font_size_value = round(float(font_size_value.group(1)) * BASE_REM)

    return str(round(font_size_value)) + "px"

def get_token_type(data):
    attributes = data["attributes"]
    category = attributes["category"]

    if category in COMPONENTS:
        token_type = attributes["type"]
    elif category == "typography":
        token_type = attributes["item"]
        if token_type in TYPOGRAPHY_WITH_SUBITEMS:
            token_type = attributes["subitem"]
    else:
        token_type = category

    if token_type in CHROMA_TOKEN_TYPE_MAP:
        token_type = CHROMA_TOKEN_TYPE_MAP[token_type]

    return token_type

def get_token_value(data, token_type):

    if "original" in data:
        original = data["original"]["value"]

        if original[:4] == "rgba":
            has_curly_braces = bool(re.search(r"\{|\}", original)) # curly braces means it has a token reference
            value = original if not has_curly_braces else data["value"]
        else:
            value = prepend_with_system_name(original)

    else:
        value = data["value"]

    if token_type == "boxShadow":
        value = process_box_shadow(value)
    
    if token_type == "fontSizes":
        value = process_font_size(value)

    if token_type == "lineHeights" and value != "auto" and not is_inherited_token(value):
        value = str(int(float(value) * 100)) + "%"

    return value

def convert_token(data, selected_tokens = {}, depth=0):
    # is a token
    if "attributes" in data:
        token_type = get_token_type(data)
        value = get_token_value(data, token_type)

        processed_token = {
            "value": value,
            "type": token_type,
        }

        if "comment" in data:
            processed_token["description"] = data["comment"]

        return processed_token

    # is a token group, so process children
    else:
        children = {}
        for key in data:
            if len(selected_tokens) == 0:
                # no selected tokens, so process all children
                children[key] = convert_token(data[key], depth=depth+1)
            else:
                # only include selected tokens
                if key in selected_tokens:
                    children[key] = convert_token(data[key], selected_tokens[key], depth=depth+1)

        return children


# === Main Process ===

# Initialize log
log = []
timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

log_message("# 🎨 Chroma Design Token Converter", log)
log_message("", log)
log_message(f"**Conversion started:** {timestamp}", log)
log_message("", log)
log_message("", log)

log_message("## 📂 Configuration", log)
log_message("", log)
log_message(f"- **Working directory:** `{BASE_DIR}`", log)
log_message(f"- **Input file:** `{INPUT_FILE_NAME}`", log)
log_message(f"- **Output file:** `{OUTPUT_FILE_NAME}`", log)
log_message("", log)
log_message("", log)

input_file = BASE_DIR / INPUT_FILE_NAME

# Check if input file exists
if not input_file.exists():
    log_message("## ❌ Error", log)
    log_message("", log)
    log_message(f"Could not find `{INPUT_FILE_NAME}` in the current directory.", log)
    log_message("", log)
    log_message(f"Please make sure `{INPUT_FILE_NAME}` exists at: `{BASE_DIR}`", log)
    log_message("", log)
    
    # Save log before exiting
    changelog_file = BASE_DIR / CHANGELOG_FILE_NAME
    save_changelog(log, changelog_file)
    print(f"\n❌ Conversion failed. See {CHANGELOG_FILE_NAME} for details.\n")
    sys.exit(1)

log_message("## 📥 Loading Input File", log)
log_message("", log)
log_message(f"✓ Found `{INPUT_FILE_NAME}`", log)
log_message("", log)

# Load the input file
log_message(f"⏳ Loading `{INPUT_FILE_NAME}`...", log)
log_message("", log)
try:
    chroma = load_json_ordered(input_file)
    log_message(f"✓ Successfully loaded input file\n", log)
    
    # Extract Chroma version if available
    chroma_version = "Unknown"
    if "assets" in chroma and "version" in chroma["assets"]:
        chroma_version = chroma["assets"]["version"]
        log_message(f"✓ Chroma version detected: **{chroma_version}**", log)
    
    log_message("", log)
except json.JSONDecodeError as e:
    log_message("## ❌ Error", log)
    log_message("", log)
    log_message(f"Invalid JSON in `{INPUT_FILE_NAME}`", log)
    log_message("", log)
    log_message(f"```", log)
    log_message(f"{str(e)}", log)
    log_message(f"```", log)
    log_message("", log)
    
    # Save log before exiting
    changelog_file = BASE_DIR / CHANGELOG_FILE_NAME
    save_changelog(log, changelog_file)
    print(f"\n❌ Conversion failed. See {CHANGELOG_FILE_NAME} for details.\n")
    sys.exit(1)
except Exception as e:
    log_message("## ❌ Error", log)
    log_message("", log)
    log_message(f"Error loading file: {str(e)}", log)
    log_message("", log)
    
    # Save log before exiting
    changelog_file = BASE_DIR / CHANGELOG_FILE_NAME
    save_changelog(log, changelog_file)
    print(f"\n❌ Conversion failed. See {CHANGELOG_FILE_NAME} for details.\n")
    sys.exit(1)

log_message("", log)

output_file = BASE_DIR / OUTPUT_FILE_NAME
output = {}

log_message(f"## 🔄 Processing Token Groups", log)
log_message("", log)
log_message(f"**Total groups to process:** {len(TOKENS_TO_PROCESS)}", log)
log_message("", log)

token_count = 0
warnings = []
errors = []

for i, (token_group, selected_tokens) in enumerate(TOKENS_TO_PROCESS.items(), 1):
    
    if token_group not in chroma:
        warning_msg = f"- `{token_group}` - ⚠️ Not found in input file, skipping"
        warnings.append(warning_msg)
        continue
    
    try:
        output[token_group] = convert_token(chroma[token_group], selected_tokens)
        
        # Count tokens in this group
        def count_tokens(obj):
            if isinstance(obj, dict):
                if "type" in obj and "value" in obj:
                    return 1
                return sum(count_tokens(v) for v in obj.values())
            return 0
        
        group_token_count = count_tokens(output[token_group])
        token_count += group_token_count
        log_message(f"- `{token_group}` - ✓ Processed ({group_token_count} tokens)", log)
    except KeyError as e:
        error_msg = f"- `{token_group}` - ❌ Missing key {str(e)}"
        errors.append(error_msg)
    except Exception as e:
        error_msg = f"- `{token_group}` - ❌ {str(e)}"
        errors.append(error_msg)

log_message("", log)

# Add warnings section if any
if warnings:
    log_message("### ⚠️ Warnings", log)
    log_message("", log)
    for warning in warnings:
        log_message(warning, log)
    log_message("", log)

# Add errors section if any
if errors:
    log_message("### ❌ Errors", log)
    log_message("", log)
    for error in errors:
        log_message(error, log)
    log_message("", log)

log_message("", log)

log_message(f"## 📊 Summary", log)
log_message("", log)
log_message(f"- **Total tokens processed:** {token_count}", log)
log_message(f"- **Token groups processed:** {len(output)}", log)
log_message(f"- **Warnings:** {len(warnings)}", log)
log_message(f"- **Errors:** {len(errors)}", log)
log_message("", log)

# Save output
log_message(f"## 💾 Saving Output", log)
log_message("", log)
log_message(f"Saving to `{OUTPUT_FILE_NAME}`...", log)
log_message("", log)
try:
    save_json_ordered({SYSTEM_NAME: output}, output_file)
    log_message(f"✓ Successfully saved output file to `{output_file}`", log)
    log_message("", log)
except Exception as e:
    log_message("### ❌ Error", log)
    log_message("", log)
    log_message(f"Error saving file: {str(e)}", log)
    log_message("", log)
    
    # Save log before exiting
    changelog_file = BASE_DIR / CHANGELOG_FILE_NAME
    save_changelog(log, changelog_file)
    print(f"\n❌ Conversion failed. See {CHANGELOG_FILE_NAME} for details.\n")
    sys.exit(1)

log_message("", log)
log_message("## ✅ Conversion Complete!", log)
log_message("", log)
log_message(f"All files have been successfully generated.", log)
log_message("", log)

# Save changelog
changelog_file = BASE_DIR / CHANGELOG_FILE_NAME
save_changelog(log, changelog_file)

print(f"\n✅ Conversion complete! Check the log file: {CHANGELOG_FILE_NAME}\n")