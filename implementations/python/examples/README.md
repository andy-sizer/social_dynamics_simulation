# V3 Social-Group Prototype Examples

## Deterministic group/party representation probe

Run from this directory's parent, implementations/python:

    PYTHONPATH=src python examples/group_dynamics_probe.py

The script constructs two persistent communities, changes temporary party composition over time, and includes a visitor with no persistent-group membership. It prints JSON diagnostics for persistent group size, party affiliation profiles and membership episodes.

This is a synthetic engineering/scientific design probe. It demonstrates what the current representation can express; it is not calibrated to primate or human data and does not test mechanisms that cause groups to form, persist or dissolve.
