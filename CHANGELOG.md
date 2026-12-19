# Changelog

## [Unreleased]

### Changed

- The workflows use the newer pinned versions of the actions they call.
- The test of a hanging step no longer fails when the ended process disappears while it is being read.

## [0.0.1]

### Added

- Repository skeleton: the manifest-driven discovery, version comparison, signature and SHA-256 checks, staged install and update with backups and rollback,
  command line and windows in eight languages.
- No release key is configured, so the release channel installs nothing.
