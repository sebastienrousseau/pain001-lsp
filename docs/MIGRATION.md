<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Migration guide

This guide covers moving payment-data authoring workflows to `pain001-lsp` and
tracking breaking changes across pre-1.0 releases.

## Migrating from JSON Schema validation alone

Many editors attach a static JSON Schema (for example through `yaml-language-server`
or VS Code's built-in JSON language service) to payment-data files. Moving to
`pain001-lsp` keeps schema diagnostics and adds domain checks that JSON Schema
cannot express:

1. **Install the server** in an isolated tool environment or your project
   environment:

   ```sh
   pipx install pain001-lsp
   ```

2. **Point your LSP client at `pain001-lsp`** for JSON and CSV payment-data
   buffers, passing the target ISO 20022 version in `initializationOptions`:

   ```json
   {
     "messageType": "pain.001.001.09"
   }
   ```

3. **Scope non-payment JSON files if needed.** `pain001-lsp` suppresses
   diagnostics on arbitrary JSON files (`package.json`, `tsconfig.json`), and
   in VS Code you can restrict `pain001.filePattern` (for example to
   `**/*.pain.json`) so completion and formatting apply only to payment buffers.

What changes after switching:

- `debtor_account_IBAN`, `creditor_account_IBAN`, `charge_account_IBAN` and
  `*_agent_BIC` fields are checked with `pain001.validation` (mod-97 check
  digits and BIC structure), surfacing warnings before batch generation runs.
- `.csv` files receive per-cell diagnostics from the core CSV engine.
- Code actions insert missing required fields for the active message type in
  one step.

## Migrating from post-save CLI validation scripts

If your workflow previously ran `pain001` from an `on-save` hook or CI script:

- Keep `pain001` in CI as the release gate over committed payment batches.
- Run `pain001-lsp` in the editor for keystroke-level feedback backed by the
  exact same core schemas and validators.
- If custom tooling imported `pain001.lsp`, import the pure helpers from
  `pain001_lsp.server` (`compute_diagnostics`, `compute_diagnostics_csv`,
  `completion_items`, `hover_text`, `missing_required_fields`,
  `build_insert_text`) instead.

## Release-to-release upgrades (`0.0.x`)

`pain001-lsp` releases in lockstep with `pain001` (`0.0.1` increments):

- Upgrade `pain001-lsp` and `pain001` together so the server's schemas and
  validators match your CLI and library version.
- Since `pygls` 3.0.0 compatibility was widened (`pygls >= 2.1, < 4`), existing
  environments on `pygls` 2.x and fresh installs resolving `pygls` 3.0.0 both
  work without configuration changes.
- Output changes to diagnostic messages, completion payloads or helper dict
  keys are treated as breaking changes and recorded in
  [`CHANGELOG.md`](https://github.com/sebastienrousseau/pain001-lsp/blob/main/CHANGELOG.md).
