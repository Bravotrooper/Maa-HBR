# Customization

## Contents

- [Issue templates](#issue-templates)
- [VSCode extensions](#vscode-plugins)
- [Code formatters](#code-formatters)

## Issue templates

A good template saves you and your users a round of questions and helps you find the
problem faster.

Borrowing from the [MAA](https://github.com/MaaAssistantArknights/MaaAssistantArknights)
project templates, we provide a set of options that fits how `MaaFramework` is actually
used.

You can simply replace `MXX` with your own project name in the files under
`.github/ISSUE_TEMPLATE` and start using them.

## VSCode extensions <a id="vscode-plugins"></a>

Good extensions make development much more productive.

- [Maa Pipeline Support](https://marketplace.visualstudio.com/items?itemName=nekosu.maa-support) | MaaFramework extension with debugging, screenshots, ROI picking and colour picking
- [markdownlint](https://marketplace.visualstudio.com/items?itemName=DavidAnson.vscode-markdownlint) | Markdown linting extension

## Code formatters

Formatting keeps the code style consistent, makes the code easier to read and lowers
maintenance cost.

The formatters currently enabled are:

| File type | Formatter |
| --- | --- |
| JSON/Yaml | [prettier](https://prettier.io/) |
| Markdown | [MarkdownLint](https://github.com/DavidAnson/markdownlint-cli2) |

`oxipng` is also used to compress PNG images losslessly.

### Format code automatically with pre-commit hooks

1. Make sure Python and Node are available on your machine

2. Run the following commands in the project root

    ```bash
    pip install pre-commit
    pre-commit install
    ```

If `pre-commit` still cannot be run after installing it with pip, make sure the pip
install location is on your `PATH`.

From then on the formatters run automatically on every commit, so your code stays
compliant.

### Formatter configuration

#### Oxipng

Corresponds to this part of `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/shssoichiro/oxipng
  rev: v9.1.2
  hooks:
    - id: oxipng
      args: ["-q", "-o", "2", "-s", "--ng"]
```

[Argument reference](https://github.com/shssoichiro/oxipng)

#### MarkdownLint

Corresponds to this part of `.pre-commit-config.yaml`:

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

Configuration file `docs/.markdownlint.yaml`, [rules](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md)

#### Prettier

Corresponds to this part of `.pre-commit-config.yaml`:

```yaml
- repo: https://github.com/pre-commit/mirrors-prettier
  rev: v4.0.0-alpha.8
  hooks:
    - id: prettier
      types_or:
        - yaml
        - json
```


Configuration file `.prettierrc.yaml`, [options](https://prettier.io/docs/en/options.html)

The `prettier-plugin-multiline-arrays` plugin is used to keep multi-line arrays; you can
drop it if you do not need that. The related files are `package.json` and
`package-lock.json`.
