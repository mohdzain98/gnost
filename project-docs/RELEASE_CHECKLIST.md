# Release checklist

One-time setup (done by the maintainer, not by CI)
- PyPI: trusted publisher for repo `mohdzain98/gnost`, workflow `release.yml`, environment `pypi`.
- TestPyPI: same, environment `testpypi`.
- GitHub environments `pypi`, `testpypi`, `npm`, `maven` (add required reviewers on `pypi` if wanted).
- npm: `gnost-cli` org created, placeholders published (`packaging/npm-placeholders/PUBLISH.md`), then per package (`gnost-cli` and each `@gnost-cli/<platform>`): trusted publisher = repo `mohdzain98/gnost`, workflow `release.yml`, environment `npm`.
- Maven Central: Sonatype Central Portal account, namespace `io.github.mohdzain98` verified (via GitHub), a user token, and a GPG key (private key armored, public key on keyserver.ubuntu.com). Secrets in the `maven` environment: `MAVEN_CENTRAL_USERNAME`, `MAVEN_CENTRAL_PASSWORD` (the Portal user token), `MAVEN_GPG_PRIVATE_KEY`, `MAVEN_GPG_PASSPHRASE`.
- GHCR: after the first image push, set the `gnost` package visibility to public.
- Branch protection on `main`: require `test (3.9..3.12)`, `other-os (windows-2022)`, `installed-package`, `npm-launcher`, `vendored-libraries`, `maven-plugin (8, 11, 17, 21)`, and require branches to be up to date before merging. Tests run on pull requests (and weekly), not again after the merge, so these checks are the gate. The macOS workflow (`macos.yml`, one job: tests, both wheels, binary, smoke test) is not required: macOS runners queue for long. It runs weekly, by hand, and on pull requests that change `pyproject.toml`, `gnost_core/**`, `rust-toolchain.toml`, the binary scripts or `release.yml`; check it by hand on such a pull request. The Tests and Build binaries workflows cancel an older run of the same pull request; releases never cancel.
- After the first successful OIDC PyPI publish: delete the old `PYPI_API_TOKEN` secret.

Each release
1. Branch `release/X.Y.Z` from `dev`; set `__version__` in `gnost/__init__.py` and the same number in `gnost_core/Cargo.toml` (SemVer form, `0.10.0-rc.1` for `0.10.0rc1`; a test checks it, and maturin takes the wheel's version from the Cargo file).
2. Update `CHANGELOG.md`; run `pytest`, `ruff check .`.
3. Dry run: tag `vX.Y.ZrcN` (for example `v0.5.0rc1`). This publishes to TestPyPI, npm `next`, Docker `rc`, and a GitHub pre-release. `release.yml` has a Windows gate: a final tag fails if the Windows tests fail; a release candidate skips the Windows npm package instead. Fix anything that fails, then repeat with the next `rc`.
4. Final version: set `__version__`, `MAVEN_PLUGIN_VERSION` in `gnost/utils/integrations.py` (a test fails if it differs from a final version), and the `@vX.Y.Z` / plugin pins in README.md and docs (`ci.rst`, `install.rst`, `index.rst`). Merge the PR to `main`, tag `vX.Y.Z` on `main`.
5. Maven: release candidates never upload to Central (`smoke-maven` builds and tests the plugin and runs it against the GitHub pre-release). For the final tag, open https://central.sonatype.com/publishing/deployments after the `publish-maven` job and press Publish. Published versions cannot be deleted. The upload is about 0.1 MB (the plugin does not carry the binaries), well under Central's monthly limit.
5b. The `wheels` job builds 7 wheels (Linux glibc and musl on x86_64 and aarch64, macOS arm64 and x86_64, Windows x64) and `sdist` the source; all go to one PyPI project. Check the file list on the PyPI page after an rc.
5a. Watch the `Release` run, then the `verify` job. Every channel must report `gnost X.Y.Z`.
5c. macOS runners can queue for hours, so a release candidate leaves macOS out: no macOS wheels, binary, npm package or verify checks (the Linux and Windows ones run as usual). Set the repository variable `RC_MACOS=true` before tagging to include them, and delete it afterwards. A final release always builds and requires macOS. The release calls `macos.yml` (runner: repository variable `MACOS_RUNNER`, default `macos-15`; target and minimum: macOS 11.0, checked by `scripts/check_macos_minos.py`), which uses one macOS runner for tests, both wheels and the binary, so the queue is paid once. Before a final release, run the `macOS` workflow by hand (or open the pull request: it runs there) and check macOS on this machine if you can. The x86_64 wheel is run under Rosetta when the runner has it; otherwise the job summary says `built, not run`.
6. To skip Maven for a release that does not touch the plugin, set the repository variable `SKIP_MAVEN=true` before tagging and delete it afterwards.
7. If a publish step failed, re-run the failed jobs; publishing is idempotent (PyPI skips existing files, npm and the release upload skip what exists).
8. The `Verify installs` workflow also runs weekly against the latest PyPI release.
