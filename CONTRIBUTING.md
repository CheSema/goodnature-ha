# Contributing

Run `make test` with Python 3.11 or later. Run `make package` with zip and unzip installed. The release asset is `dist/goodnature.zip`. Run the Home Assistant smoke test using the Docker command in [.github/workflows/check.yml](.github/workflows/check.yml). It replays synthetic identifiers and observed status sequences without reaching a trap.

When changing packet handling, include regression cases for duplicate, stale and incomplete packets. Separate field observations from hypotheses. Reports in English or Russian are welcome.

Keep raw BLE dumps, addresses, identifiers, private paths, credentials and Home Assistant configuration out of issues and commits. Share only anonymized five-byte suffixes. Report suspected security issues privately to the maintainer.

For releases, match the tag to the manifest version with a leading v. Build from a clean checkout, check the ZIP contents, run tests and upload goodnature.zip as a GitHub release asset. Use a pre-release for experimental versions.
