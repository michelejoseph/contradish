# Verification, reconstruction and accountability

**CONFIDENTIAL. Local only, pending counsel. Nothing here is implemented or to be disclosed.** 22 December 2026. A
companion to the distinction governance principle note.

Each claim is labelled:
- **[measured]**: run here, offline, on the Demonstration A register;
- **[known]**: established in the literature cited;
- **[proposed]**: our formulation or argument, not established;
- **[open]**.

No novelty is assumed; where the literature already holds a result, it is credited to it.

## What this finds

Verifying that something is what it claims to be preserves a capacity to reconstruct it, unless verification depends on
something the would-be reconstructor lacks. That is a consequence of information theory and is long understood
(password hashing and query-reconstruction attacks are its best-known forms). What follows from it for institutions is
less often stated: a mechanism kept for accountability can, by itself, defeat a legitimate extinction.

Five answers, each developed below:
1. Public, exact verification of what a value is amounts to a reconstruction oracle over the possible values. It is
   avoided only by keeping a secret from the verifier, by values too numerous to guess (under computational limits),
   by a guarded oracle, or by verifying something coarser than identity.
2. Accountability can survive without reconstruction, but only for questions settled before the content is gone. After
   a perfectly hiding extinction, no new question about the content can be answered by anyone.
3. Verification rights can be scoped, transferred and extinguished by controlling the secret that verification needs.
   Deniability is not extinction: it removes the power to convince others, not the power to confirm a guess.
4. Mechanisms that are each acceptable alone compose. Four that each left at least 2,001 candidates left 9 together.
   Combining verifiers strengthens tamper detection and weakens confidentiality at the same time.
5. An intelligence can compute the least it must keep to honour a declared set of obligations. It cannot determine the
   set, and extinction forecloses obligations no one has yet recognized.

## The questions

### 1. Attestation, the sixth power [proposed]

**Attestation** is who may vouch to a third party that a distinction exists, existed, or was handled in a given way.
It is separate from the other five powers. The literature demonstrates the separation:
- **Recovery without attestation.** Non-attributable email leaves a thief holding the content, while publishing old
  signing keys removes their ability to convince anyone it is authentic
  ([Specter, Park and Green 2021](https://www.usenix.org/conference/usenixsecurity21/presentation/specter-keyforge)).
- **Verification without transferable attestation.** A designated verifier is convinced, but cannot convince anyone
  else ([Jakobsson 1996](https://doi.org/10.1007/3-540-68339-9_13) (not read in full)).
- **Attestation without recovery.** A hiding commitment lets anyone check later that something was fixed at a given
  time, without anyone learning what it was ([Pedersen 1991](https://doi.org/10.1007/3-540-46766-1_9) (not read in
  full)).

The six powers are now:
1. capture;
2. preservation;
3. recovery;
4. interpretation;
5. attestation;
6. extinction.

None of them confers another.

### 2. Verification and reconstruction

**The absolute part [known; our statement of it].** Suppose a party holds retained data R and can test, for any
candidate c, whether the content equals c, and the test never errs. Then the content is a function of R together with
the set of possible values, and the party can recover it by testing candidates. That costs at most as many tests as
there are possible values. The expected number depends on how the values are distributed: guessing theory relates it
to entropy ([Massey 1994](https://doi.org/10.1109/isit.1994.394764) (not read in full);
[Arikan 1996](https://doi.org/10.1109/18.481781) (not read in full)).

More generally, any test that a party can pass with an advantage over chance carries information about the content.
Perfect secrecy rules that out ([Shannon 1949](https://doi.org/10.1002/j.1538-7305.1949.tb00928.x) (not read in
full)). Quantitative information flow measures how much such a test leaks
([Smith 2009](https://doi.org/10.1007/978-3-642-00596-1_21) (not read in full);
[Alvim 2012](https://doi.org/10.1109/csf.2012.26) (not read in full)). Answering enough independent queries about a
database accurately enough lets an adversary reconstruct it
([Dinur 2003](https://doi.org/10.1145/773153.773173) (not read in full)).

So two properties can't hold together, even against an adversary with unlimited computing power:
- perfectly hiding extinction;
- public, exact verification of identity.

**Measured [measured].** On the Demonstration A register, a destroyed $8,000 limit was recovered:
- after 8,001 guesses from the next entry's hash link;
- after 17 guesses from the owner's signature alone;
- after 6 guesses once four other leaks had narrowed it (section 5).

**When verification does not give reconstruction:**

| Condition | Guarantee | Depends on |
|---|---|---|
| The verifier lacks a secret needed to verify (a MAC key, a designated verifier's key, a commitment's opening) | conditional | the secret staying secret, and that party's key being destroyed when the right is withdrawn |
| The content is salted with enough randomness that guessing is infeasible | conditional | a computationally bounded adversary; useless once the salt must be disclosed for verification |
| Verification is an online oracle that limits and logs queries | conditional | a trusted, available party or hardware that enforces the limit |
| Only a coarser property is verified (for example, "within the limit") | conditional | zero-knowledge soundness; still leaks the property itself (section 5) |
| No one verifies identity at all after extinction | absolute | nothing, but then nothing about the content can be checked again |

### 3. Accountability without reconstruction

**Distinguish what accountability needs [proposed].**
- **Answerability** (who acted, under which rule, when) needs no content and can survive extinction entirely.
- **Compliance** (that the content met a rule) can be proved in zero knowledge over a hiding commitment, revealing only
  that it complied ([Goldwasser 1989](https://doi.org/10.1137/0218012) (not read in full); range proofs in
  [Bünz 2018](https://doi.org/10.1109/sp.2018.00020) (not read in full)).
- **Fulfilment of an extinction duty** can be attested, but not proved in general: a collector may keep copies the
  record cannot reveal. The deletion-compliance definition of
  [Garg, Goldwasser and Vasudevan 2020](https://doi.org/10.1007/978-3-030-45724-2_13) requires the collector's whole
  state after deletion to look as though the data had never been sent. They note that deletion can't be verified in
  general, only under storage bounds or other assumptions. Secure erasure is provable only where the device's memory
  is known and bounded ([Perito 2010](https://doi.org/10.1007/978-3-642-15497-3_39) (not read in full);
  [Karvelas 2014](https://doi.org/10.1007/978-3-319-10879-7_30) (not read in full)).

**Existing practice already does much of this [known].**
[Frankle and colleagues 2018](https://www.usenix.org/conference/usenixsecurity18/presentation/frankie) built an
accountability system for sealed surveillance orders:
- judges, agencies and companies publish commitments;
- they prove in zero knowledge that a request matches an order and that the response stayed within it;
- they compute aggregate statistics by multi-party computation;
- commitments are opened when seals expire.

Its stated leaks are linkage, timing, message length unless padded, and cover-sheet metadata. It also states that
whether logged events match the real ones can't be enforced technically. Accountability without disclosure is
therefore established practice, not a new idea.

**The limit after extinction [proposed, following from section 2].** Once content is gone behind a perfectly hiding
commitment whose opening is destroyed, the only questions answerable are those proved before destruction. Any later
question, including one about a distinction no one had yet learned to recognize, cannot be answered.

This is the precise cost of extinction. It is why extinction needs standing rather than a judgment of irrelevance.

### 4. Verification rights

**Scope [known].**
- A designated verifier signature convinces only the named verifier. In strong forms, only that verifier can check it
  at all ([Saeednia 2004](https://doi.org/10.1007/978-3-540-24691-6_4) (not read in full)).
- Undeniable signatures need the signer's cooperation to verify
  ([Chaum 1990](https://doi.org/10.1007/0-387-34805-0_20) (not read in full)).
- A zero-knowledge statement fixes, by its wording, exactly what property can be checked.

**Transfer [proposed].** A verification right is transferred by handing over the secret it depends on, or by
re-issuing a designated proof to the successor. That is a form of key transfer and so counsel-gated in contradish.

**Withdrawal and extinction [conditional].** A verification right can be extinguished by destroying the secret it
needs. That is only as good as the erasure, which is attested and not proved (section 3). Key destruction as a means
of revocation goes back to [Di Crescenzo 1999](https://doi.org/10.1007/3-540-49116-3_47) (not read in full).

**Deniability is not extinction [measured; inference ours].** Off-the-record messaging publishes authentication keys
after use, so transcripts can't prove who wrote them
([Borisov 2004](https://doi.org/10.1145/1029179.1029200) (not read in full)). KeyForge does the same for email by
publishing expired signing keys. On our register, with the owner's signing key treated as published:
- anyone could forge a valid signature on a different amount ($7,500);
- the retained signature still confirmed only the true $8,000.

Deniability ends attestation (convincing others) but leaves the reconstruction oracle intact. The KeyForge paper does
not discuss this guessing case, as far as the parts read show; the observation is ours.

**Continuity [proposed].** Institutional continuity rarely needs a successor to verify what a value was. It needs the
successor to verify that obligations were met. So split verification into two kinds:

| Kind | Handling | Survives extinction? |
|---|---|---|
| Of compliance (content-free or zero-knowledge, public) | inherited | yes |
| Of content (secret-dependent, scoped to whoever has standing) | extinguishable | no |

Where a successor genuinely needs to verify content, for example in a live dispute, extinction must wait until the
conflict is settled by the rule in the principle note.

### 5. Combining mechanisms

**Measured [measured].** Whole amounts from 0 to 1,000,000 (19.9 bits), with four mechanisms a reasonable owner might
each accept:

| Mechanism | Candidates left | Bits leaked |
|---|---:|---:|
| a public proof that the value is within the department head's $10,000 limit | 10,001 | 6.6 |
| ciphertext length showing a four-digit amount | 9,000 | 6.8 |
| an in-force view noting that the limit was raised from $5,000 | 995,000 | 0.0 |
| a published rule that limits are multiples of $500 | 2,001 | 9.0 |
| any two together | at least 18 | |
| **all four together** | **9** | **16.8** |

With all four combined, the retained signature then confirmed the value on the 6th guess. The domain and the
mechanisms are illustrative choices; the arithmetic is exact.

**Known [known].** Releases that are each privacy-acceptable can be combined to identify individuals
([Ganta 2008](https://doi.org/10.1145/1401890.1401926) (not read in full)). Differential privacy is the framework in
which leakage is designed to add up predictably across releases
([Dwork 2006](https://doi.org/10.1007/11681878_14) (not read in full)).

**Proposed.** Combining verification mechanisms that rest on independent assumptions has opposite effects:
- **Integrity improves:** tampering is caught if any one mechanism catches it. That is the reason for
  independent checkers and external heads.
- **Confidentiality worsens:** content leaks if any one mechanism leaks it.

So a leakage budget can't be judged mechanism by mechanism, or by each mechanism's owner. It has to be held at the
level of the distinction, by whoever holds the preservation and recovery powers over it.

### 6. Relinquishing, obligations kept

**Proposed, drawing on existing contradish work.** A distinction can be extinguished without extinguishing an
obligation that arose from it when the obligation's fulfilment can be checked from what is kept. What can be kept:
- a coarser function of the content;
- a discharge record;
- a commitment whose opening an entitled party holds.

The least that must be kept for a declared set of rights is the forgetting floor already in `forget.py`: zero-error
functional compression with side information, after Witsenhausen. Anything beyond the floor may be relinquished as far
as those declared rights are concerned. The exact floor is a graph colouring problem, so it is exact only in small
worlds; bounds are easier.

**What an intelligence can and cannot determine [proposed].**
- **It can compute** the floor for a declared set of obligations.
- **It cannot determine** which obligations exist or who holds them. That is standing.
- **It cannot account** for obligations no one has yet recognized: an extinction forecloses them (section 3).

So the answer to question 5 is yes for the declared, and no in principle for the undeclared.

## Results and prior art

### 7. Absolute and conditional results

| Statement | Kind |
|---|---|
| Exact public identity-verification and perfectly hiding extinction cannot coexist | absolute (information-theoretic) |
| After perfectly hiding extinction, no new question about the content is answerable | absolute |
| Deletion cannot be proved in general against a collector who may keep copies | absolute ([Garg 2020](https://doi.org/10.1007/978-3-030-45724-2_13)) |
| Leakage from independently released mechanisms can combine | absolute in general; the size of the effect depends on the mechanisms |
| Salting makes retained hashes and signatures resistant to guessing | conditional on bounded adversaries and the salt staying secret |
| Zero-knowledge compliance proofs reveal only the property proved | conditional on cryptographic assumptions and, for some systems, setup trust |
| Proof of secure erasure | conditional on a bounded, known device memory |
| Key destruction ends verification and recovery | conditional on trusted erasure or trusted hardware; attested, not proved |
| A guarded oracle bounds reconstruction by its query limit | conditional on a trusted, available enforcer |
| Redaction that keeps a signature valid without revealing the redacted part | conditional on the scheme's privacy property and standard assumptions ([Brzuska 2010](https://doi.org/10.1007/978-3-642-13708-2_6)) |

### 8. Existing mechanisms

| Problem in contradish | Existing mechanism | What it leaves open |
|---|---|---|
| Owners' signatures over plaintext confirm guesses (section 4 of the principle note) | redactable signatures with a proven privacy property ([Brzuska 2010](https://doi.org/10.1007/978-3-642-13708-2_6); earlier [Johnson 2002](https://doi.org/10.1007/3-540-45760-7_17) (not read in full) and [Steinfeld 2002](https://doi.org/10.1007/3-540-45861-1_22) (not read in full)), or signing salted commitments rather than plaintext | structural leaks (a weakness Brzuska and colleagues found in [Kundu 2008](https://doi.org/10.14778/1453856.1453876) (not read in full)); length and metadata; whether portable acts survive the change |
| A hash chain breaks when an entry is removed | chameleon-hash redactable chains ([Ateniese 2017](https://doi.org/10.1109/eurosp.2017.37) (not read in full)) | a trapdoor holder is a new authority, and old copies keep the original |
| A data structure's layout reveals what was deleted | history-independent data structures ([Naor 2001](https://doi.org/10.1145/380752.380844) (not read in full)) | append-only logs are history-dependent by design |
| A formal target for "forgotten" | deletion-compliance ([Garg 2020](https://doi.org/10.1007/978-3-030-45724-2_13)); weak deletion-compliance, which allows what was already revealed ([Godin 2021](https://doi.org/10.1109/pst52912.2021.9647774)) | both assume an honest collector |
| Accountability without disclosure | commitments, zero-knowledge and multi-party computation ([Frankle 2018](https://www.usenix.org/conference/usenixsecurity18/presentation/frankie)) | stated leaks of linkage, timing and length |
| Verifying preservation without disclosure | proofs of retrievability and data possession ([Juels 2007](https://doi.org/10.1145/1315245.1315317) (not read in full); [Ateniese 2007](https://doi.org/10.1145/1315245.1315318) (not read in full)) | none for this purpose |
| Delegated, accountable modification of signed content | sanitizable signatures ([Ateniese 2005](https://doi.org/10.1007/11555827_10) (not read in full); accountability properties in [Brzuska 2009](https://doi.org/10.1007/978-3-642-00468-1_18) (not read in full)) | the sanitizer is a designated authority |
| Erasure of stored data | cryptographic erasure and media sanitization ([NIST SP 800-88r2](https://doi.org/10.6028/nist.sp.800-88r2) (not read in full); survey in [Reardon 2013](https://doi.org/10.1109/sp.2013.28) (not read in full)); publicly verifiable deletion with trusted hardware ([Hao 2016](https://doi.org/10.1109/tdsc.2015.2423684) (not read in full)) | attestation rather than proof |
| What flows where, formally | noninterference ([Goguen 1982](https://doi.org/10.1109/sp.1982.10014) (not read in full)); language-based information flow ([Sabelfeld 2003](https://doi.org/10.1109/jsac.2002.806121) (not read in full)); controlled release ([Sabelfeld 2009](https://doi.org/10.3233/jcs-2009-0352) (not read in full)) | treats release as a policy, not as a power held by those with standing |

### 9. Negative results

1. Deniability does not extinguish; the retained signature still confirmed the true amount [measured].
2. Mechanisms acceptable one at a time left 9 candidates together [measured].
3. Extinction forecloses every question not proved beforehand, including ones not yet recognized [proposed,
   information-theoretic].
4. Extinction can only be attested in general [known].
5. Chameleon redaction leaves old copies and creates a trapdoor authority [known].
6. Unlearning in models can't be verified from the model alone, on Thudi and colleagues' argument (USENIX Security
   2022; not read in full). Erasure from learned systems is harder than from records (see also
   [Bourtoule 2021](https://doi.org/10.1109/sp40001.2021.00019) (not read in full)).
7. Nothing in this review suggests that the contradish combination of portable signatures, a public hash chain and
   public checkers can support legitimate extinction without a format change.

## Open questions and counsel

### 10. Open questions

1. Can portable owner attestation (the property that let a departed owner's act survive replacement) be kept while
   using redactable signatures or signed commitments? Recovery cost is then measured again.
2. How should a leakage budget held at the level of a distinction be represented, and who sets it when standing
   conflicts?
3. Is there a useful notion of "questions proved before extinction" that an institution can plan for, such as a
   standard set of compliance statements committed alongside every act?
4. Can successor institutions inherit verification of compliance with no content verification at all, for every
   obligation in a realistic delegation of authority? Where they can't, what is the smallest content verification
   they need?
5. Does an extension of the forgetting floor with extinction rights produce infeasible combinations? How often, in
   realistic policies?

### 11. For counsel

Several mechanisms in section 8 are established prior art and narrow what could be claimed. That includes redactable
and designated-verifier signatures, zero-knowledge accountability and chameleon redaction. What may remain:
- the separation of six powers as governed by standing;
- compliance verification inherited across generations, with content verification scoped and extinguishable;
- a leakage budget held at the level of the distinction.

These need counsel's review before any disclosure. Nothing has been built.

Sources (not web results):
- Measured: Claude Science runs on `demo/inheritance-demo/work/gen1/approvals.acts/register.jsonl`, plus
  `demo/guess/guess.py`.
- Code: `contradish/forget.py`.
- The companion note: Distinction governance principle CONFIDENTIAL.

Coverage:
- Garg 2020, Godin 2021, KeyForge, Brzuska 2010 and Frankle 2018 came to me as an automatic summary of their full text,
  not the text itself, so check an exact definition against the paper before reusing it; the other papers are marked.
- Crossref was busy when I rechecked the DOIs. Each was matched to its record through OpenAlex or an earlier Crossref
  lookup, and OpenAlex listed none as retracted. The Crossref retraction check was not repeated for all of them.
- This review covers the eight areas asked for, plus accountability and deletion formalization. It is not exhaustive:
  data-protection law, archival appraisal and the machine unlearning literature were covered only in passing.
