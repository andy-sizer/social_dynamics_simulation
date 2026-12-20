# Archived Library snapshot: GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2.0.4/GIT_WORKFLOW_CAPABILITY_ASSESSMENT_2026-12-18.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# Git workflow capability assessment — 2026-12-18

## Correction to the previous approach

The appropriate workflow for normal development is a local Git working copy connected to the GitHub remote. The previous attempt to transfer files individually through GitHub's Git-data API was an unsuitable substitute for this workflow and should not be the default approach.

For an existing repository, the normal command is:

```bash
git clone https://github.com/andy-sizer/social_dynamics_simulation.git
cd social_dynamics_simulation
```

`git clone` creates the local repository and configures its remote (normally `origin`). `git init` is used to initialise a new local repository; `git remote add origin URL` then connects it to an existing remote. There is no standard `git create URL` command for cloning an existing repository.

The expected development cycle is to fetch/pull, create or switch to a working branch, edit files in the working tree, run tests and benchmarks locally, inspect the diff, commit, and push. Releases/tags should be created only after the intended baseline has been committed and verified.

## What was checked in this ChatGPT session

- A Linux container is available and has Git installed (`git version 2.47.3`).
- An actual `git ls-remote https://github.com/andy-sizer/social_dynamics_simulation.git HEAD` attempt failed because the container could not resolve `github.com` (`Could not resolve host`). Thus this container currently cannot clone, fetch, or push to GitHub over the network.
- The connected GitHub integration exposes GitHub API operations, including repository inspection, blob/tree/commit creation, branch creation, and ref updates. It does not expose a shell-backed local clone/working-tree/push operation. Its Git-data operations are lower-level API operations and should not be mistaken for a local Git development environment.
- GitHub Desktop is a genuine local Git client. GitHub's documentation confirms it can clone a repository to a local directory and sync local changes with GitHub. The repository page's **Code → Open with GitHub Desktop** flow is supported. GitHub Desktop must be signed in with the intended account (`andy-sizer`).
- GitHub's command-line instructions use `git clone URL`; GitHub CLI also supports `gh repo clone OWNER/REPOSITORY`.

## Consequence for V2.0.4 publication

No V2.0.4 source baseline has yet been committed to the repository by a local Git clone/push workflow. The existing `main` branch remains at scaffolding commit `71c455d6cf52a54d23dc4b072c3ef19d70adbcc6` as last verified. No `v2.0.4` release tag or `work/v2.0.5` branch has been created. Do not create either until the V2.0.4 source tree is added, tested, committed, and verified as the baseline.

## Recommended operating rule going forward

Use a real local Git environment with network access and authentication to the `andy-sizer` GitHub account (for example GitHub Desktop on the user's computer, or a suitable Codespace/development environment). Keep the repository working tree as the unit of work. Use GitHub connector API calls only for discrete GitHub-hosted operations that cannot be handled through the local Git client, not as the routine mechanism for uploading a source tree.

## Sources

- GitHub Docs, “Cloning a repository”: https://docs.github.com/en/repositories/creating-and-managing-repositories/cloning-a-repository
- GitHub Docs, “Cloning and forking repositories from GitHub Desktop”: https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop
- GitHub Docs, “Connecting to your code locally”: https://docs.github.com/en/get-started/start-your-journey/connecting-to-your-code-locally