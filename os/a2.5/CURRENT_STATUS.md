# Current status — 2026-12-20

A2.5-R3, branch work/a25-reasoning-core.

## Verified under QEMU TCG

- Boot, JIS selection, MATEHOME mount and clean poweroff.
- Guest automatic DEG17 startup, ALLELSE selectable startup, OS-only mode.
- Independent DEG17 stop/restart; CATALNID remains responsive.
- Caller UID identification, board lookup: (0,0) 混沌, (8,8) 対処, 恐怖 at (3,8).
- Guest cannot read other participant homes or stop DEG17.
- DEG16 UID/GID 1116, empty home mode 700.
- DEG16/17 non-interactive sudo attempts rejected (password required, exit 1); this alone does not prove absence of sudo authorization.
- Module and pipeline self-tests: 2 tests, 6.223 seconds, OK. Not an inference benchmark.

## Pending

Physical USB validation, clean-room reproduction, non-snapshot persistence, full autonomous reasoning, original Ladder reference comparison, individual model training, additional user startup authorization, communication application, TTY expansion, dependency licensing audit.

Original A2.4 philosophy not recovered verbatim. Scientific validity of research theories is not established by software tests.
