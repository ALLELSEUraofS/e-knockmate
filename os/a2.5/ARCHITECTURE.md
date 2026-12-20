# Architecture / A2.5-R3

Linux x86_64, BusyBox, Python 3.13, MATEHOME, cgroups, external authentication.

| Account | UID | Role |
|---|---:|---|
| root | 0 | System maintenance |
| guest | 1000 | Restricted interactive user |
| allelse | 1001 | Designated non-root administrator |
| catalnid | 1101 | Resident communication |
| deg16 | 1116 | Empty independent training environment |
| deg17 | 1117 | Independent reasoning service |

CATALNID and DEG17 use separate local Unix sockets and peer credentials. Guest starts DEG17 automatically when installed; ALLELSE selects OS-only or DEG17 startup. CATALNID transport remains resident independently of model execution. DEG17 supports independent stop and restart. AI accounts have no designated sudo privileges.

Eight experimental modules: Semantic Board, Ladder Arithmetic, MAEV, Cognitive VM, Meaning Preservation, Verification, Dialogue and Learning Ledger. The service exposes status, ping and board lookup, not full autonomous reasoning. DEG16 training and CATALNID model startup menu entries remain placeholders.
