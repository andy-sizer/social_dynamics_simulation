# Repository Architecture

**Status:** Adopted  
**Decision:** PROJ-REPO-001

## Governing principles

1. **One scientific specification, multiple implementations.** Scientific rules are independent of programming language.
2. **Shared conformance tests.** Implementations are checked against common test cases and expected behaviour.
3. **Separate performance benchmarking from scientific correctness.** Speed does not establish scientific validity.
4. **Language-specific dependency management.** Each implementation manages its own dependencies and build configuration.
5. **Add languages only when justified.** Additional implementations require a reason grounded in profiling, maintainability, deployment, or scientific needs.

## Adopted structure

```text
social_dynamics_simulation/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   ├── scientific-model/
│   ├── architecture/
│   ├── api-contracts/
│   └── release-notes/
├── implementations/
│   ├── python/{src,tests,benchmarks,pyproject.toml}
│   ├── rust/{src,tests,Cargo.toml,README.md}
│   └── julia/{src,test,Project.toml,README.md}
├── shared/{configurations,test-cases,reference-results}/
├── experiments/{designs,results,analysis}/
└── benchmarks/{workloads,reports}/
```

Language-specific manifests and executable scaffolding will be added when those implementations are established. Rust and Julia are placeholders, not a commitment to implement them now.

## Version distinctions

- **Scientific model release:** version of the scientific rules, e.g. V2.0.5.
- **Implementation language:** Python, Rust, Julia, or another language.
- **Implementation release:** a particular implementation of a particular model release, e.g. Python implementation of V2.0.5.

Changing language alone does not create a new scientific model version. Each implementation must satisfy the same scientific specification and shared conformance tests.

## Responsibilities

This repository holds software, technical documentation, tests, benchmarks, and reproducible computational artefacts. The Project Library holds the wider research record, evidence register, decisions, requirements, and publication register. Cross-reference them using stable document/decision IDs and Git commit hashes where appropriate.

## Development conventions

Preserve frozen baselines. Develop each new release on its own working branch. Keep approved stable releases on `main` and use immutable version tags. Avoid elaborate branching workflows unless a concrete need arises.
