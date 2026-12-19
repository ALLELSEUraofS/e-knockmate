# A2.5 Regression Record

Date: 2026-12-20

## Public candidate

- Build: PASS
- Kernel identity: PASS
- Locked Debian packages: 8/8 PASS
- Locked sudo binaries: 6/6 PASS
- Keyboard maps: 2/2 hash match
- Public shadow authentication lock: PASS
- Output file permissions: PASS

## QEMU regression

- Guest boot: PASS
- Guest UID 1000: PASS
- Resident UID 1101: PASS
- Resident startup: PASS
- mate ping: PASS
- mate status: PASS
- Guest sudo rejection: PASS
- Guest shadow access rejection: PASS
- Root old password rejection: PASS
- Root new password rejection: PASS

## Observed memory

QEMU allocation: 512 MiB
Virtual CPUs: 1

Guest free output, KiB:

    total  473228
    used    26656
    free   414376

Swap: 0
AI model: off

## Pending

- Physical hardware validation
- Final private build regression
- AI runtime regression
- Independent dependency reconstruction
- Independent signing key authentication
- Full publication audit
