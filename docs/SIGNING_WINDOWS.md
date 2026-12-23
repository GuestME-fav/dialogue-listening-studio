# Code signing policy

The project plans to use Authenticode through SignPath Foundation's free open-source program. The source archive has a published SHA-256, and the Windows portable preview is unsigned. SignPath requires an existing release in the format to be signed, an open-source license, verifiable builds, and approval for each signing request. [SignPath Foundation](https://signpath.org/) · [Program terms](https://signpath.org/terms)

- Publish the source, a tested Windows package, its signature status, corresponding source, and SHA-256. The [public Windows preview](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) includes the portable ZIP and the setup EXE. [SignPath Foundation application](https://signpath.org/apply)
- The owner controls the repository, identifies the release team, and approves signing requests. Enable multi-factor authentication on the participating accounts. After acceptance, document the authors, reviewers, and signing approvers in the public repository using confirmed identities.
- Use local CI to build and test Windows candidates. With SignPath's GitHub integration, the artifact submitted for signing must come from reviewed source, run on a GitHub-hosted runner, and be available as a workflow artifact. Standard runners are free for public repositories. Submit a signing request after SignPath accepts the project. [GitHub origin verification](https://docs.signpath.io/trusted-build-systems/github) · [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions)
- Associate the project executable with its source tag, CI recipe, `ProductName`, and `ProductVersion`. Preserve third-party signatures. For installers, submit the files and packaging layers approved by the program.
- Build eSpeak from reviewed source with `scripts/build_espeak_windows.py`, then pass its payload to `scripts/ci.py build --portable-only --espeak-payload`. Package the result with `scripts/ci.py windows-signing-input`. Use `actions/upload-artifact@v7` with `archive: false` to upload the ZIP directly. The [portable signing configuration](../packaging/signpath-portable.xml) selects the project EXE and verifies the name and the version supplied as `version`. [Artifact configuration syntax](https://docs.signpath.io/artifact-configuration/syntax) · [GitHub integration](https://docs.signpath.io/trusted-build-systems/github)
- Code signing applies to distributed software. The app processes text and audio locally. [Data handling for Desktop and Gradio](PRIVACY.md)

## Build the unsigned signing input

The [Windows unsigned signing input workflow](../.github/workflows/windows-signing-input.yml) uses a GitHub-hosted Windows x64 runner. It publishes the unsigned ZIP directly, alongside a separate workflow artifact with the SHA-256, file inventory, Python environment and eSpeak build record. Keep the run URL, source commit, unsigned ZIP and evidence together. GitHub workflow artifacts expire after 14 days.

The historical 0.2.4 input was built from commit `e8f6aa8cc6f8862016d3562f72a42a44ef74abd0`. Its workflow artifact is `17446590370` and its SHA-256 is `28285316cb3ade132a4fbcaeff59653a18235ef196786eb46300d0b14913a149`. The project-list freeze recurred on this exact ZIP. It is retained in `release/windows-x64-0.2.4-signing-qa/` for comparison. When the owner resumes signing, build a fresh hosted input from the accepted source and run the project-list acceptance procedure on that exact input. [Historical Windows run](https://github.com/GuestME-fav/dialogue-listening-studio/actions/runs/50819461127) · [Windows QA](WINDOWS_ACCEPTANCE.md#024-project-list-accessibility-qa)

Use the Windows x64 CPython 3.11.18 build pinned in the workflow to reproduce the reviewed native library set. Use that interpreter to run the commands below and start with fresh output directories. The eSpeak preparation script checks the SHA-256 of the source and toolchain archives before extraction and builds the payload offline. Use `--downloads` to reuse a directory of upstream archives. [CPython distribution](https://github.com/astral-sh/python-build-standalone/releases/tag/20261211) · [eSpeak tool archive lock](../packaging/windows-espeak-toolchain.json) · [Redistributed runtime library sources](../packaging/windows-notices/eSpeak-NG/MinGW/SOURCES.md)

```powershell
$reviewedPython = 'C:\tools\python\python.exe'
& $reviewedPython scripts/prepare_windows_espeak.py .\.build\signing-espeak
& $reviewedPython scripts/ci.py build --portable-only --espeak-payload .\.build\signing-espeak\espeak\payload --build-root .\.build\signing-windows
& $reviewedPython scripts/ci.py windows-signing-input .\.build\signing-windows\dist\KokoroListeningStudio --release-root .\.build\signing-input
```

## Verify the signed portable ZIP

Keep the exact unsigned ZIP from the trusted build and its build-time SHA-256. Obtain the expected certificate thumbprint from the approved signing configuration. Use the version from the source tag. On Windows, pass those values and the ZIP downloaded from the completed signing request to the release verifier.

```powershell
py -3.11 scripts/verify_windows_release.py $unsignedZip $unsignedSha256 $signedZip windows-signed-inventory.json --version $version --signer-thumbprint $approvedThumbprint
```

The verifier compares the ZIP file lists and hashes, allowing only the project EXE to change. It checks Windows Authenticode status, the approved certificate, timestamp certificate, product name, and product version. It prints the signed ZIP hash and writes a new inventory on success. Use the signing request to confirm the build origin, then repeat acceptance testing on that exact ZIP before publishing it. For manual verification, use `signtool verify /pa /v /tw`. [Windows Authenticode](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-authenticodesignature) · [SignTool verification](https://learn.microsoft.com/en-us/windows/win32/seccrypto/using-signtool-to-verify-a-file-signature)

Build a Setup containing the signed app from the extracted, verified signed ZIP. Compare the rebuilt Setup payload with that signed ZIP and rerun Windows install and uninstall acceptance. Record the signatures of the outer Setup EXE and the embedded app EXE separately. Submit the outer Setup for signing after the program approves that installer scope. [Windows Setup verification](../BUILD_DESKTOP.md#build-the-per-user-windows-setup)

## SignPath Foundation application

The repository owner can submit the application with the links below. Provide the release team and approval contacts using the accounts that will hold those roles. Identify the portable ZIP as the release format and the project EXE inside it as the signing target. The build includes third-party libraries with their own licenses and signatures. [Application](https://signpath.org/apply) · [Project requirements](https://signpath.org/terms)

| Application information | Project reference |
| --- | --- |
| Public source and license | [Dialogue Listening Studio source](https://github.com/GuestME-fav/dialogue-listening-studio) · [MIT License](../LICENSE) |
| Existing Windows release | [0.2.0 setup, portable ZIP, inventory, and matching source](https://github.com/GuestME-fav/dialogue-listening-studio/releases/tag/v0.2.0-preview) |
| Build recipe and signing target | [Windows build guide](../BUILD_DESKTOP.md#build-espeak-ng-from-source-for-distribution) · [Artifact configuration](../packaging/signpath-portable.xml) |
| Data handling | [Privacy and local processing](PRIVACY.md) |
