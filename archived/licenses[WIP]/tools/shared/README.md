# Shared Resources

This directory contains shared resources used by all license generator tool implementations (Python, Rust, Go).

## Structure

- `licenses/` — Canonical license text files used by all generator tools.
- `licenses.json` — Machine-readable manifest of supported licenses, ICU templates, and language aliases.

## Usage

Each tool implementation should reference the license files from this shared directory rather than maintaining its own copy. This eliminates duplication and ensures all tools stay in sync when licenses are added or updated.

### For tool developers

When adding a new license:
1. Add the `.txt` file to `shared/licenses/`
2. Add the license identifier to `licenses.json`
3. Each tool implementation will automatically pick it up (see individual tool READMEs for details)
