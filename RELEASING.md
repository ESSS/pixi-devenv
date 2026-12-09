# Releasing

We do not publish this package on PyPI, using the tool directly from the conda-forge package.

To make a new release:

1. Pick the version following [semver](https://semver.org): any **Breaking** entry in the `CHANGELOG.md` means a major release.
1. Create a branch `release-X.Y.Z`.
1. Update the `version` field in `pyproject.toml`.
1. In the `CHANGELOG.md`, rename `## UNRELEASED` to `## X.Y.Z` and add the release date below it, as `*YYYY-MM-DD*`.
1. Review the new `CHANGELOG.md` section:
   * Compare it with the PRs merged since the last release (`git log --oneline <last-tag>..HEAD`) and add any missing entries.
   * Check every **Breaking** entry has porting instructions, and that the version picked above matches the entries.
   * Fix grammar, typos and stale wording.
1. Run `uv lock` to update the pixi-devenv version in its lock file. 
1. Open a PR.
1. Once approved, create a [new GitHub release](https://github.com/ESSS/pixi-devenv/releases/new) using the `release-X.Y.Z` branch as source:
   * Use `X.Y.Z` (no `v` prefix) as both the tag and the title.
   * Click *Generate release notes*.
   * For a major release, add a **Breaking** note at the top linking to the porting instructions in the `CHANGELOG.md`, as the generated notes only list PR titles.
1. Merge it (**do not squash**).

Eventually the conda-forge bot will pick up the new release and open a PR in the [pixi-devenv feedstock](https://github.com/conda-forge/pixi-devenv-feedstock),
but you can kick-start the process by creating [a new issue](https://github.com/conda-forge/pixi-devenv-feedstock/issues/new/choose) (follow the instructions in the issue body). 
