# 🎨 Chroma Design Token Converter

A Python script that parses through Chroma design tokens and does two things:
1. Converts them to a JSON format readable by the Tokens Studio plugin on Figma. 
2. Filters for only the tokens or token groups needed as defined by the user.

## ✨ Features

- **Multiple token type support**: Colors, border radius, border width, box shadows, typography, grid, a few component-specific tokens
- **Smart value processing**: Automatically converts rem to px, processes box shadows, and formats line heights
- **Token inheritance**: Preserves and properly formats token references
- **Detailed logging**: Generates a comprehensive markdown log file for every conversion (`conversion_log.md`)
- **Error handling**: Gracefully handles missing files, invalid JSON, and processing errors
- **Selective processing**: Configure which token groups and properties to convert

## 🚀 Getting Started

### Prerequisites

- Python 3.6 or higher
- No external dependencies required (uses only standard library)

### Installation

1. Clone or download this repository
2. Place your `chroma.json` file in the same directory as `chroma_converter.py`

### Usage

Simply run the script from the command line:

```bash
python3 chroma_converter.py
```

### Output Files

The script generates two files:

1. **`output_chroma_tokens.json`** - The converted design tokens, which you can then import into Tokens Studio
2. **`conversion_log.md`** - A detailed log of the conversion process

## 📁 Input File Format

The script expects a `chroma.json` file which is JSON representation of the Chroma design system. Replace this file with the latest tokens from this link in this format:  `https://chromadesignsystem.com/latest/tokens/<brand>/web/{theme/<theme-name>/}all/brand.json`. The theme part is optional, only if the brand has themes.

For example: 
1. https://chromadesignsystem.com/latest/tokens/cgu/web/all/brand.json
2. https://chromadesignsystem.com/latest/tokens/cgu/web/theme/navy/all/brand.json

## ⚙️ Configuration

You can customize which token groups to process by modifying the `TOKENS_TO_PROCESS` dictionary in the script:

```python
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
    "badge" : { "borderRadius": {} },   # Process only borderRadius from badge
    "input" : { "height": {} },         # Process only height from input
}
```

- Empty dictionary `{}` means process all tokens in that group
- Nested dictionary allows selective processing of specific properties

## 🔄 Token Processing

### Supported Token Types

| Token Type | Processing |
|------------|------------|
| Colors | Preserved as-is, supports both Hex and rgba values |
| Border Radius | Passed through unchanged |
| Border Width | Passed through unchanged |
| Box Shadows | Parsed into structured format with x, y, blur, spread, color (type defaulted to dropShadow) |
| Font Sizes | Converted from rem to px (as of Niseko, Jutro doesn't support rem font sizes with percentage line heights) |
| Font Weights | Passed through unchanged |
| Line Heights | Converted to percentage format |

### Token References

Token references (e.g., `{color.foundation.primary.default}`) are automatically prefixed with the system name to create namespaced references like `{chroma.color.foundation.primary.default}`.

## 📊 Conversion Log

The generated `conversion_log.md` file includes:

- Timestamp of conversion
- Configuration details (directories, file names)
- Processing status for each token group
- Number of tokens converted per group
- Any warnings or errors encountered
- Summary statistics

Save this log file with the version number for future reference (e.g. `conversion_log_Chroma_v13.1.1.md`). Otherwise, it will be replaced when you run the script on the next round.

## 🛠️ Customization

### Change System Name

Modify the `SYSTEM_NAME` constant to change the namespace prefix:

```python
SYSTEM_NAME = "chroma"  # Change to your design system name
```

### Adjust Base REM Value

If your design system uses a different base rem value:

```python
BASE_REM = 16  # Change to your base value (typically 16)
```

## ⚠️ Common Issues

### "Could not find chroma.json"

**Solution**: Ensure `chroma.json` is in the same directory as the script.

### "Invalid JSON"

**Solution**: Validate your JSON file using a JSON validator. Common issues include trailing commas or missing brackets.

### Token Group Not Found

**Solution**: Check that the token group names in `TOKENS_TO_PROCESS` match exactly with those in your `chroma.json` file.

---

**Last Updated:** December 2025