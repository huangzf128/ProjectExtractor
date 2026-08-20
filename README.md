# Project2AI 🚀

`Project2AI` is a strategic, zero-dependency Python utility designed to solve this exact bottleneck. It flattens and compresses your entire workspace into a **single, highly-optimized, token-saving context document** that Web AIs can ingest in one go.

---

## 🎯 The Core Problem & Use Cases (Why Project2AI?)

Most developers today use Web-based LLM chats (ChatGPT-4o, Gemini Advanced, Claude 3.5 Sonnet) because they are free or bundled in standard subscriptions. However, working on a multi-file project with these interfaces is a nightmare:

1. **The "File Upload" Barrier**: Web interfaces limit the number of files you can upload simultaneously. You often get errors like *"Too many files uploaded"* or *"File size limit exceeded"*.
2. **The "Context Fragmentation" Trap**: Copying files one-by-one scatters your code. The AI loses track of file paths, imports, and cross-file dependencies, leading to broken suggestions.
3. **The Token Drain**: Codebases are filled with boilerplate, bulky third-party SVGs, inline comments, and endless formatting spaces. These drain your valuable token memory limits for no logical reason.


### 💡 The Project2AI Solution:
By running `Project2AI`, you compile your entire workspace into **one single `.txt` file** designed as a "Developer Sandbox" for the AI:
* **Upload Once, Zero Friction**: Just drag and drop **one** compiled file or `Ctrl+A` -> `Ctrl+V` the entire payload directly into the chatbox.
* **Flawless AI Comprehension**: Files are neatly wrapped in XML tags (`<file path="src/main.ts">...</file>`). This structured layout lets the LLM naturally map imports and trace dependencies with 100% precision.
* **Massive Token Savings**: By eliminating comments, compressing JSON profiles, and removing redundant SVG vectors, your codebase size shrinks by up to **50% - 70%** without losing a single line of logical code.

---

## ✨ Key Features

- **📂 Visual Project Mapping**: Generates a clean, customizable directory tree (filtered of clutter) so the AI gets immediate structural context.
- **⚡ 3-Tier Multi-Language Compression Engine**:
  - **Tier 1 (Lossless)**: Removes redundant blank lines and trailing whitespaces while preserving all code logic and formatting.
  - **Tier 2 (Lossy)**: Removes inline/block comments optionally, strips trivial getters/setters, contracts syntax sugars (e.g., shorthand `if` returns), and removes spacing around symbols securely.
  - **Tier 3 (Aggressive Skeletonization)**: Replaces class/method/function bodies with ellipsis (`...` or `pass`). The AI sees the exact signatures and structural APIs without wasting tokens on implementations!
- **🌐 Dedicated Language Strategies**:
  - **Python**: Uses a robust Abstract Syntax Tree (AST) transformer to safely extract docstrings and strip implementations without breaking syntax.
  - **JavaScript & TypeScript**: Includes safe symbol spacing, ReDoS guards for minified files, and brace-matching signature parsers.
  - **Java**: Parses Java classes to strip trivial accessors and skeletonize method declarations.
  - **Configuration Files**: Lossless minification of JSON, XML, YAML, TOML, and CONFIG files.
- **🌿 SVG Evaporation**: Automatically detects inline SVGs and strips out token-heavy path vectors, leaving a lightweight placeholder tag.
- **🎯 Scope-Targeted Packaging**: Filter your compilation to run only on specific target files or subfolders with global pattern wildcards.


## 📐 High-Level Architecture

`Project2AI` is built around three loose-coupled modules, keeping the root structure incredibly flat and clean:

```text
Project2AI/
├── main.py                  # CLI entry point, argument validator, & orchestrator [cite: 200, 201, 334]
├── p2ai_config.py.template  # Config template containing defaults (tracked) [cite: 221]
├── p2ai_config.py           # Local configuration overrides (git-ignored) 
├── common/                  # Shared utilities
│   └── path_utils.py        # Path processing & ignore/wildcard pattern matching [cite: 142, 242]
├── mapper/                  # Module 1: Directory Tree Generator
│   ├── __init__.py
│   └── tree_mapper.py       # Recursively scans and maps folder structures [cite: 202, 203, 204]
├── compressor/              # Module 2: Strategy-Based Minifiers 
│   ├── __init__.py          # Tactics router and central registry [cite: 143, 144, 245]
│   ├── base.py              # Abstract Base Class defining compression tiers [cite: 146, 147]
│   ├── generic.py           # Preprocessors: UTF-8 BOM, spacing, SVG evaporation [cite: 156, 157, 262, 263, 264]
│   ├── python.py            # AST-driven docstring stripper & skeletonizer [cite: 188, 190, 191]
│   ├── javascript.py        # Spacing/symbol minifier & bracket shorthand contractor [cite: 170, 175, 183, 184]
│   ├── java.py              # Java method skeletonizer and comment remover [cite: 160, 162, 165]
│   └── config_file.py       # Layout compressor for configuration formats [cite: 154, 155]
└── packager/                # Module 3: XML Context Packer
    ├── __init__.py
    └── xml_packager.py      # Streams combined mapping & codes safely to disk 
```


# 🚀 Quick Start

## 1. Clone & Set Up  
Clone this repository to your local machine:

```
git clone [https://github.com/huangzf128/Project2AI.git]
cd Project2AI
```

## 2. Run on a Project
Simply run main.py and point it to the directory of the target project you want to analyze:

```text
python main.py /path/to/your/target-project
```
On your very first run, Project2AI will automatically copy p2ai_config.py.template into p2ai_config.py. You can modify p2ai_config.py locally to adjust ignore rules or tweak compression limits.

