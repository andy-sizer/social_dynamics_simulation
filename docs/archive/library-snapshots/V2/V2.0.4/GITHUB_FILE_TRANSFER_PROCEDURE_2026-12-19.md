# Archived Library snapshot: GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md

**Original Library path:** `/social dynamics/V2/V2.0.4/GITHUB_FILE_TRANSFER_PROCEDURE_2026-12-19.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# GitHub File Transfer Procedure

**Project:** Social Dynamics Simulation  
**Adopted:** 19 December 2026  
**Status:** Default transfer procedure for text files, irrespective of file size, subject to practical service limits.

## Purpose

Use one consistent, integrity-checked procedure to transfer text files from the ChatGPT execution environment or Project workspace into the GitHub repository. Do not maintain separate small-file and large-file procedures when the same verified method applies.

## Default procedure for text files

1. Identify the exact source file and intended repository path.
2. Stage the file temporarily in the Project Library only when the GitHub connector cannot access the source directly.
3. Read the complete staged text through the Files service.
4. Preserve the original text exactly, including its final newline (the Files read path may omit a trailing line feed; verify and restore it only when the source has one).
5. Create or update the file in the intended GitHub branch.
6. Fetch the file back from GitHub.
7. Compare the Git blob SHA with the expected SHA computed from the exact source bytes. Do not report transfer success until the hashes match.
8. Remove the temporary staging copy after successful verification.
9. Record the destination path, commit and verification result when the transfer is part of a release or controlled change.

## Binary files

Binary files must use a byte-preserving transfer method. Do not pass binary content through text decoding, newline normalisation or other transformations. Verify the exact bytes with a cryptographic hash after transfer. If a reliable binary-preserving route is unavailable, report the limitation rather than substituting a lossy text method.

## Scope and safeguards

- The default text procedure applies to all text files, not only large files, provided the full content fits within the practical limits of the Files and GitHub services.
- File size alone does not determine which procedure to use.
- Preserve the user's source file; do not silently reformat, normalise line endings or alter content during transfer.
- Use the agreed active unversioned source filenames. Preserve historical versions through Git history, tags and releases rather than parallel versioned source files in the working tree.
- Use the normal branch and pull-request workflow for repository changes. Do not bypass review by committing directly to `main`.
- Temporary Library staging is a transfer bridge, not a permanent duplicate source of truth.

## Provenance

This procedure was demonstrated by transferring and hash-verifying the V2.0.4 Python source files into `andy-sizer/social_dynamics_simulation`. The verified Git blob hashes are recorded in `V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md`.