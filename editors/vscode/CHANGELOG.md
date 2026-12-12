<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

The extension ships at the pain001 suite's version.

## 0.0.98

- Release with pain001-lsp 0.0.98. Editor diagnostics and commands are unchanged.

## 0.0.97

- Release with pain001-lsp 0.0.97. Editor diagnostics and commands are unchanged.

## 0.0.96

- Release with pain001-lsp 0.0.96. Editor diagnostics and commands are unchanged.

## 0.0.95

- Release with pain001-lsp 0.0.95. Editor diagnostics and commands are unchanged.

## 0.0.94

- Release with pain001-lsp 0.0.94. Editor diagnostics and commands are unchanged.

## 0.0.93

- Release with pain001-lsp 0.0.93. Editor diagnostics and commands are unchanged.

## 0.0.92

- Release with pain001-lsp 0.0.92. Editor diagnostics and commands are unchanged.
- The `minimatch` override moves to `^11.0.8` (lockfile 11.0.9), clearing GHSA-cf2h-pxjq-68xw, GHSA-hqmv-qgp3-jx75 and GHSA-c859-jr93-m5j4.

## 0.0.91

- Release with pain001-lsp 0.0.91. Editor diagnostics and commands are unchanged.

## 0.0.90

- Release with pain001-lsp 0.0.90. Editor diagnostics and commands are unchanged.

## 0.0.89

- Release with pain001-lsp 0.0.89. Editor diagnostics and commands are unchanged.

## 0.0.88

- Release with pain001-lsp 0.0.88. Editor diagnostics and commands are unchanged.

## 0.0.87

- Release with pain001-lsp 0.0.87. Editor diagnostics and commands are unchanged.

## 0.0.86

- Release with pain001-lsp 0.0.86. Editor diagnostics and commands are unchanged.

## 0.0.85

- Release with pain001-lsp 0.0.85. Editor diagnostics and commands are unchanged.

## 0.0.84

- Release with pain001-lsp 0.0.84 and the suite publication audit. Editor diagnostics and commands are unchanged.

## 0.0.83

- Version aligned with the suite (pain001 0.0.83; nothing in the
  extension changed).

## 0.0.82

- Version aligned with the suite (pain001 0.0.82; nothing in the
  extension changed).

## 0.0.81

- Version aligned with the suite (pain001 0.0.81; nothing in the
  extension changed).

## 0.0.80

- Version aligned with the suite (pain001 0.0.80, a security release
  of the core's REST API; nothing in the extension changed).

## 0.0.79

- Version aligned with the suite.
- New `pain001.filePattern` setting (default `**/*.json`): the glob of
  JSON files sent to the language server, for example `**/*.pain.json`.
- With pain001-lsp 0.0.79, files such as `package.json` and
  `tsconfig.json` no longer get payment diagnostics.

## 0.0.78

- Version aligned with the suite.

## 0.0.77

- Version aligned with the suite. 0.0.76 was prepared but never
  published; its changes ship in 0.0.77.

## 0.0.76 (not published)

- Version aligned with the suite.
- minimatch is overridden to 11 (GHSA-g3hv-75wg-m249); the
  language client's 5.1.9 is gone from the bundle.

## 0.0.75

- Version aligned with the suite.

## 0.0.74

- Packaged with `@vscode/vsce` 4 on Node.js 22; the lockfile no longer
  carries braces or markdown-it, which had open advisories.
- The `pain001.messageType` setting offers `pain.001.001.13` and
  `pain.008.001.08`, the two types the server supported but the
  setting did not list.
- Version aligned with the suite.

## 0.0.72

- Version aligned with the suite.

## 0.0.71

- Version aligned with the suite.

## 0.0.70

- Packaged as a `.vsix` on every release of pain001-lsp; installable
  from the release page without the Marketplace.
- Version aligned with the suite.
