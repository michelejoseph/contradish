# Corrections to this folder's results (2026-12-24)

These corrections come from the later investigation in `research/foreclosure-and-relational/`. Its PROOFS.md, Part IV, has the proofs.

1. **The one-bit result holds only when n is a multiple of 4.**
   - For n ≡ 0 (mod 4), the exact optimum is 5n/8 + 1/2, as stated.
   - For n ≡ 2 (mod 4), the exact optimum is 5n/8 + 1/2 + 1/(2n).
   - The earlier check used only n = 8, 16, 32, 64 and 96, all multiples of 4, so the n ≡ 2 case was never tested.
   - A finite-n proof now exists, through a linear-assignment form.
   - Exhaustive search over all two-class encodings, for every n up to 18, found that a consecutive split is optimal.
2. **The ledger L is necessary for verifiable protection, not for protection itself.**
3. **The invariance theorem covers a precisely limited class of transformations.**
   - The intelligence has no write access to S, M, K or L.
   - It cannot originate registrations, or registration is resistant to Sybil attacks.
   - It has no influence over deadlines or over access to the channel.
   - It cannot reverse protective acts.
   - The independent structure stays outside its control.
4. **"Hold" protections assumed no opposing claimants.**
   - With m claimants who have opposite directions on the same decision, a universally protective action exists with probability (m+1)/2^m.
5. **Necessity claims are model-relative.**
