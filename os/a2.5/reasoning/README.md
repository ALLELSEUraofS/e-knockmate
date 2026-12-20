# Independent reasoning core — development baseline

Base: work/a25-os, os/a2.5. Keep existing guest and build behavior unchanged until integration tests pass.

## Work packages

- [ ] Preserve and audit original specifications separately from derived implementations.
- [ ] 6x6 and 9x9 semantic boards; immutable coordinates, directed learned transitions.
- [ ] Attractor and reversal operators, validated against original specifications.
- [ ] QuantumLadder integer arithmetic adapter; verify existing runtime before defining ABI.
- [ ] DSG / MAEV and emotion transitions; preserve independent evaluation axes.
- [ ] Typed arrows and recognition-operation VM.
- [ ] Meaning-subject preservation and OZ transformation.
- [ ] Misrecognition checks and six-layer policy.
- [ ] check / trust / actspeak interfaces.
- [ ] Provenance-aware training extraction and replay.
- [ ] Standalone CLI, unit tests, offline CPU execution, guest integration.

## Constraints

Python standard library first; C-portable data structures. Unknown operations remain undefined rather than guessed. Geometric adjacency is not semantic equivalence. Keep source, derived code and training data separate. No private conversation data, excluded persona data, credentials or unpublished source archives in this public repository. Use synthetic fixtures for public tests. No automatic merge into the OS baseline.

## Status

Development branch initialized. Implementation, source audit, compilation and hardware validation are pending.
