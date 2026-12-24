# Commitment registry (built 2026-12-04)

Spec: docs/REGISTRY.md (contradish.registry/1). Files: contradish/registry.py, registry_server.py, registry_check.py (standalone, stdlib), registry_demo.py, cli_registry.py, tests/test_registry.py (17 tests).

## How it works
- **Registration:** an organization signs a policy program plus a binding of each source to keys (owner key bound to `registered_by`).
- **Changes:** each is a signed submission with an effective date. Malformed, unauthenticated or replayed submissions are refused at the door and not logged. Authenticated ones are certified for standing and logged, refused ones included.
- **Log:** the existing certificate log. Each certificate's subject carries the commitment, the registration digest, the signed submission and the version digest before and after.
- **Witnesses:** the existing cosignature format; `contradish registry witness SOURCE --state S --post URL`.
- **Verifier:** registry_check.py is shipped inside every published registry under `check/`. It applies edits with its own code, picks the governing version by effective date, and classifies a claimed version as matching, out of date, not yet in force, or changed outside the registry.

## Verified
- The demo: 11 of 11 steps as expected.
- A live HTTP run: token, 403 on a wrong key, refused changes logged, witness post, path traversal blocked.
- Full suite: 2,931 passed.

## Limits and next steps
- Authority is fixed at registration; amending `sources` under a charter is not built.
- The owner key is not tied to the real organization (`--org-key`; publish the key on the organization's own site).
- Not hosted anywhere yet; needs a host and a domain.
- No browser verifier for affected people yet; the JS primitives exist in receipt_verify.js.
- Publishing is a full copy on every write.
