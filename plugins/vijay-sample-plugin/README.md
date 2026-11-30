# Vijay Sample Plugin

This plugin packages the `transaction-review` skill for Codex. It reviews supplied source-control transactions, diffs, and code changes without modifying code or external systems.

## Included skill

`skills/transaction-review/` contains the reusable skill instructions and its test cases.

## Included MCP tool

`get_git_diff` returns tracked working-tree changes for an explicitly supplied local Git repository. It uses only read-only Git commands and caps returned diff content at 50,000 UTF-8 bytes by default.

`get_repo_status` is a Python MCP tool that returns the repository branch, upstream, ahead/behind counts, and changed files. It is read-only and requires an explicit `repository_path`.

`get_file_info` returns a local path's resolved name, file/directory flags, and size.

`read_text_file` reads a local UTF-8 file without modifying it. Supply `file_path`
and optionally `max_bytes` (default 10,000, allowed range 1–100,000). It returns
`file_path`, `content`, `bytes_returned`, and `truncated`. A cutoff inside a UTF-8
character omits that partial character, so `bytes_returned` can be smaller than
the limit. Missing files, directories, non-regular files, permission errors,
NUL bytes, and invalid UTF-8 produce tool errors. Binary checks inspect only the
bounded prefix; truncated results do not validate the rest of a file.

Example MCP arguments:

```json
{"file_path": "/absolute/path/notes.txt", "max_bytes": 2000}
```

On macOS and Linux, MCP startup runs `server/launch.py`, which creates the installed
plugin's Python environment and installs its Python or Node dependencies when
needed. This also runs after updates, whose fresh cache directories do not include
`.venv` or `node_modules`. Setup output goes to stderr to preserve the MCP stdio
protocol, and concurrent servers share a setup lock. Python 3.10+, Node.js and npm
must be installed and available on PATH. First startup requires network access
and allows up to 180 seconds for dependency setup.

For development, install dependencies and run the tests from this directory:

```sh
npm install
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
npm test
```

The plugin registers `.mcp.json` through `.codex-plugin/plugin.json`. When calling the tool, provide `repository_path`; optionally provide `base_ref` to compare that commit with the working tree and `max_bytes` (1,000–200,000) to change the output cap.

## Included MCP resource

The `hello-mcp` server exposes this README at
`docs://vijay-sample-plugin/readme`, with MIME type `text/markdown`.

Clients discover the URI with `resources/list` and retrieve its contents with
`resources/read`. The resource has no path argument: its URI identifies the
README bundled with the running plugin version. The server locates the file
relative to its own Python module, so the process's working directory does not
affect which README it returns. Each read loads the current file contents.

The `docs://` URI is an MCP resource identifier handled by this server, not an
HTTP endpoint. `read_text_file` remains the tool for reading another file by path
with an output limit; this resource returns the complete bundled README.

Example `resources/read` parameters:

```json
{"uri": "docs://vijay-sample-plugin/readme"}
```

## Use

Install the plugin in Codex, then ask:

```text
Use $transaction-review to review this supplied code change.
```

Supply a diff or changed source along with any issue context and test evidence. See `skills/transaction-review/TEST_CASES.md` for repeatable checks.

## License

Add a license before making this plugin broadly available.
