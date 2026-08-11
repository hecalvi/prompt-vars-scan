# prompt-vars-scan

`prompt-vars-scan` scans Markdown prompt files for template variables. It is aimed at prompt collections that mix prose, examples, and reusable placeholders, such as runbooks for SSH configuration changes.

## Behaviour
- Reads an optional front matter block with a `vars` list.
- Extracts placeholders written as `{{ name }}`.
- Reports declared names that never appear in the body.
- Reports referenced names that are missing from a non-empty declaration list.
- Leaves files without a `vars` block alone, so ordinary Markdown remains quiet.
- Ignores malformed placeholder names rather than guessing.

## Usage
```sh
python -m pvars prompts/*.md --strict
```

Example finding:

```text
prompts/ssh-bastion.md: unused: region
prompts/ssh-bastion.md: undeclared: key_path (line 18)
```

Use `--json` for a machine-readable report. Without `--strict`, findings are printed and the process exits 0.

## Edge cases
- Front matter must start on the first line and close with a `---` line.
- Inline declarations such as `vars: [host, user]` are accepted.
- Duplicate references are listed once per variable in JSON output.
- Undeclared checks only run when a file declares at least one variable.

## Tests
```sh
python -m unittest discover -s tests
```

## Limitations
The parser is intentionally small: it does not evaluate template expressions, read includes, or validate variable values. It checks names and source locations only.
