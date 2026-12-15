# Personalization

## Contents

- [Issue templates](#issue-templates)
- [VSCode plugins](#vscode-plugins)
- [Code formatting tools](#code-formatting-tools)

## Issue templates

A good template saves communication time with users and helps you locate problems faster.

Borrowed from the [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights) project templates, and adapted to actual `MaaFramework` usage, here is a workable set.

Simply rename `MXX` in the template files under `.github/ISSUE_TEMPLATE` to your own project name to use them.

## VSCode plugins <a id="vscode-plugins"></a>

Good plugins can double your development efficiency.

- [Maa Pipeline Support](https://marketplace.visualstudio.com/items?itemName=nekosu.maa-support) | MaaFramework plugin providing debugging, screenshots, ROI lookup, color picking, and more
- [markdownlint](https://marketplace.visualstudio.com/items?itemName=DavidAnson.vscode-markdownlint) | Markdown syntax-check plugin

## Code formatting tools

Code formatting unifies style, improves readability, and lowers maintenance cost.

The formatting tools currently enabled:

| File type | Formatter |
| --- | --- |
| JSON/Yaml | [prettier](https://prettier.io/) |
| Markdown | [MarkdownLint](https://github.com/DavidAnson/markdownlint-cli2) |

Plus `oxipng` for lossless PNG compression.

### Automatic formatting with pre-commit hooks

1. Make sure your computer has Python and Node environments.

2. In the project root, run:

    ```bash
    pip install pre-commit
    pre-commit install
    ```

If pre-commit still won't run after installing with pip, make sure the pip installation directory has been added to PATH.

From then on, every commit automatically runs the formatters to keep your code format compliant.

### Formatting configuration

#### Oxipng

The corresponding section in `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/shssoichiro/oxipng
  rev: v9.1.2
  hooks:
    - id: oxipng
      args: ["-q", "-o", "2", "-s", "--ng"]
```

[Parameter reference](https://github.com/shssoichiro/oxipng)

#### MarkdownLint

The corresponding section in `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/DavidAnson/markdownlint-cli2
  rev: v0.13.0
  hooks:
    - id: markdownlint-cli2
      files: ^docs/.*|^README\.md$
      types:
        - markdown
      args: ["--fix", "--config", "docs/.markdownlint.yaml", "#**/node_modules"]
```

Config file `docs/.markdownlint.yaml`, [specific rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md)

#### Prettier

The corresponding section in `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/pre-commit/mirrors-prettier
  rev: v4.0.0-alpha.8
  hooks:
    - id: prettier
      types_or:
        - yaml
        - json
```

Config file `.prettierrc.yaml`, [specific rules](https://prettier.io/docs/en/options.html)

The `prettier-plugin-multiline-arrays` plugin is used here to keep multi-line arrays as-is; remove it if you don't need it.
Related files: `package.json` and `package-lock.json`.
