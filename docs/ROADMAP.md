# Cloud task list

[English](ROADMAP.md) | [简体中文](zh-CN/ROADMAP.md)

**Start with P0.1.** Run `git submodule update --init --recursive` and `git submodule status`. At the [v0.4.0-dev.1 pre-release](https://github.com/philpm/HolePunch-Cloud/releases/tag/v0.4.0-dev.1), Cloud pins `vendor/holepunch` to `2286a56`. This revision predates the console installation commands. Continue shared installer work in [HolePunch](https://github.com/philpm/HolePunch). Update both language versions of this checklist after verification.

## Baseline

- [x] Ship five native server/CLI archives and checksums for single-node Cloud.
- [x] Implement role-based setup, tenant isolation, invitations, optional registration, verification, password reset, user allowances and tunnel bandwidth allocation. Real-provider delivery still needs validation.

## P0 · Integrate the client installer

- [x] Establish a pre-installer baseline on `2286a56` for administrator and member CLI enrollment, cross-tenant denial, allocation preservation and reconnect after setup. Repeat with the reviewed installer in P0.2.
- [ ] **P0.1 · Update the shared core after review.** Pin the exact public HolePunch commit containing both installer endpoints and the console changes. Review `Cargo.lock` for necessary changes and verify a fresh recursive clone. Keep shared UI, translations, CLI and installer changes upstream. Review [Cloud dependency updates](https://github.com/philpm/HolePunch-Cloud/pulls) separately.
- [ ] **P0.2 · Verify both roles.** Follow [Development](DEVELOPMENT.md) and [Testing](TESTING.md). Build with `python3 scripts/build.py` and run both integration suites. As administrator and member, check bilingual command copying, separate one-time codes, enrollment, tunnel traffic and reconnect. Confirm cross-tenant access is denied and setup preserves ownership, bindings and allocations.
- [ ] **P0.3 · Coordinate the next pre-release.** Update bilingual installation guides, quickstarts and changelogs. Check CI and review before merging. Follow [Release](RELEASE.md) for the proposed `v0.4.0-dev.2`. Both installers use the matching Self-hosted archive and checksum for the pinned core version. Verify those public downloads on each target before announcing Cloud support.

## P1 · Small trial

- [x] Rehearse a synthetic unlabeled schema 2 migration, online backup, local restore and database rollback with the [Cloud integration test](TESTING.md).
- [ ] Test SMTP with a real provider before enabling public registration. Verify invitation, signup, email verification and password reset with test accounts. See the [administrator guide](ADMIN_MULTI_USER.md).
- [ ] Rehearse migration from an unlabeled database to Cloud schema 4 on a copy. Restore an off-host backup and exercise rollback. Check users, quotas, tokens, Noise keys and tunnel endpoints using the [deployment guide](DEPLOYMENT.md).
- [ ] Verify Linux systemd and Compose, public DNS and TLS, actual TCP/UDP/HTTPS traffic and outage recovery. Run a 24-hour mixed load with multiple users and measure bandwidth enforcement, errors and resource usage.
- [ ] Publish versioned images after validation and test a fresh release Compose deployment. Run a limited trial, monitor process health and collect onboarding feedback. Keep customer data, credentials and raw reports outside Git.

## P2 · Shared client experience

- [ ] Validate desktop one-time enrollment, opt-in background startup, upgrades and redacted diagnostics against Cloud as they land upstream. Keep desktop packaging, signing and notarization in HolePunch.

## P3 · Routing

- [ ] After single-node acceptance, design node identity, health checks, region selection, placement and failover with the shared core. Base routing decisions on measurements. Billing, cumulative transfer quotas and a separate desktop fork remain outside [Cloud scope](EDITIONS.md).
