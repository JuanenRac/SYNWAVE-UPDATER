# Changelog

## [Unreleased]

## [0.0.4] - New pictures and up to date checks

- Project manifest: maturity `functional` and evidence `simulator`, shown by the README files and the banner. Tried with automated tests and simulation, not on real hardware.
- Screenshots of the README taken again from the current programs.

- CI: the CodeQL actions are updated to their current revision.
- CI: a push starts the workflow only on `main`, so a pull request is checked once.

## [0.0.3] - Window fixes and release certificate

- README (eight languages): the quick facts give the number of automated tests. The list of repositories includes SYNWAVE-IOS.

### Changed

- The project manifest, the package description and the texts (eight languages) describe what the updater does today in place of calling it a skeleton.
- README screenshot of the window taken again with the current repositories, SYNWAVE-IOS included.
- README (eight languages) brought up to date from the shared sources: what is here today and the features row of the status table now say what is in the repository.
- On Linux the window and the terminal menu show every project at first, as on the other systems, not only the server ones.

### Fixed

- The window: the filter box shows the filter that is applied (on Linux it said all the projects while listing only the server ones), and the profile box keeps the active profile.
- The window: in a narrower window the list keeps the names of the projects and its headers no longer run into each other; the less needed columns are left out and the minimum width is 1280.
- `status`: long role and stack texts are cut with `...`, so the table stays lined up.

### Added

- The certificate of the release key is now included for the phone and watch apps (`SYNWAVE-ANDROID` and `SYNWAVE-WATCH-ANDROID`), so `android --apply` installs their published APK only when it is signed with it, without `--cert-sha256` or `--allow-unpinned` (`apksigner` of the Android build-tools is needed).
- Screenshots in the README files (`docs/screenshots`), with `tools/screenshots.py` and the `Screenshots` workflow that take them again. They show the window over clones of the public repositories.

## [0.0.2] - First release

### Added

- Manual package build (`package-build.yml`, started by hand): the Python wheel and source archive, with `SHA256SUMS` and a build-provenance attestation. The files are not signed and no release is published by it.

### Fixed

- The README in eight languages and the architecture text no longer say that no release key is configured: the public key is shipped and pinned.
- **The `min_common` reader only accepts ASCII digits:** the shared `common_gate.py` matched versions with `\d`, which also takes Arabic-Indic and fullwidth digits, so a `min_common` written with them was read as a version. It now uses `[0-9]` and ends with `\Z`; the same change is in every copy of the file and the digest in the tests is updated. Test in `tests/test_common_gate.py`.

### Security

- The public key of the SYNWAVE releases is shipped and its fingerprint pinned: the release channel now trusts release tags signed with it, and nothing else.
- **The phone app is installed only when its signer is trusted:** `android --apply` now needs the certificate of the project (the file of trusted signers, or `--cert-sha256`); no certificate is included yet, so it has to be given, and `--allow-unpinned` is the explicit way to install without that check.
- Downloads of the APK and of its release accept only https addresses of GitHub, redirects included, and the file is saved under a fixed name.

### Changed

- The name and e-mail of the author are now in the file headers and in an author section of the README in the eight languages.
- The workflows use the newer pinned versions of the actions they call.
- New deterministic tests of the signature policy that need no key or ssh-keygen: the range check of an update (too long, unlistable, git unable to run, the first refused commit is named, the signed-tags mode answers first), the reasons given when git cannot run or says nothing, and damaged allowed-signers files.
- New deterministic tests of exact limits and values that are not what they should be: the hashes and fingerprints of the phone app (63, 64 and 65 digits, spaces, colons, texts that are not text), the listing of `adb`, the hosts that may be fetched, the size limit of a download, the shared gate (modes, versions with a sign, a space, a final line break or underscores, the step below what is asked), the version readers (the build number from exactly 0.8.0, patterns with too few groups), the version of a tool and the deploy categories.
- The test of a hanging step no longer fails when the ended process disappears while it is being read.

### Fixed

- A version text with a sign, spaces, a final line break, underscores or digits of another script (`-1.2.3`, `1_0.2.3`) was read as a version; only plain numbers separated by dots are now.
- The version patterns of the project manifest, the release registry, the release tags and the version of a tool took digits of other scripts (full-width, Arabic-Indic) as numbers; they now read ASCII digits only, with a test of each.
- An answer about the newest release of the phone app with a list of files that is not a list (or with entries that are not objects) ended the `android` command with an unhandled error; it is now refused with a message, and entries that are not objects are skipped.
- A step limit of `NaN` or `Infinity` in the settings file was taken as a time and made the step fail; it now leaves the default, as a negative number does.
- A release registry whose `schema_version` was `true` or `1.0` was read as version 1; only the integer 1 is accepted, with tests.

## [0.0.1]

### Added

- Repository skeleton: the manifest-driven discovery, version comparison, signature and SHA-256 checks, staged install and update with backups and rollback,
  command line and windows in eight languages.
- No release key is configured, so the release channel installs nothing.
