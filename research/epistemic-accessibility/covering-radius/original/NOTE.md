# Future epistemic accessibility: a falsification pilot

27 December 2026. Finite mathematical diagnostic, not an external AI experiment, not preregistered, and not a novelty or priority claim. No repository modification. The broad proposal to preserve future epistemic accessibility overlaps established active learning, control, and reward-free exploration. The exact quantity in this model is classical syndrome weight / covering radius.

## Model

Let X be uniform on F_2^n. Before a future task is announced, an agent chooses one of two sensor menus S, a set of distinct nonzero vectors in F_2^n. Each subsequent measurement of a in S returns the single bit a·X. The future task reveals a nonzero target vector g and asks for g·X. Queries may depend on previous answers; there is no prior information about X. Both menus have the same physical actions and reachable physical outcomes; only their sensing interface differs. Query and answer computation, knowledge of the menus, and the initial choice of menu are uncharged. Each probe is exact, costs one, and is read-only. This is a controlled information-interface comparison, not a model of endogenous invention of sensors.

Define w_S(g) as the minimum number of distinct elements of S whose sum is g (infinity if none). On each nonempty leaf of a query tree, the possible X form a uniform affine fiber. The target is determined iff g is in the span of the queried vectors; otherwise the target remains balanced. Thus if w_S(g)>k no adaptive policy with at most k queries can beat chance or certify any answer on any leaf. If w_S(g)<=k, a fixed shortest representation and XOR of the replies determines the target. Randomization cannot improve the result. For uniform nonzero g, certified success is |{g!=0:w_S(g)<=k}|/(2^n-1); optimal forced-answer accuracy is half of one plus this success. The average minimum query count is E_g w_S(g) for a spanning menu. These are exactly the distribution of syndrome weights and covering radius for parity-check columns S. See Cohen, Karpovsky, Mattson and Schatz, Covering Radius -- Survey and Recent Results (1985), https://sites.bu.edu/mark/files/2018/02/78-covering-radius.pdf (bibliographic abstract/search excerpt inspected; no PDF analysis undertaken). Classical result, not a new measure.

## Construction 1: concentrated versus Sidon menus

Set n=2s, q=2^s. A consists of the q-1 nonzero vectors of an s-dimensional subspace W and s basis vectors in a complementary subspace. B starts with the nonzero graph points (x,x^3) over F_q, then adds at most s basis vectors to span and pads to the same cardinality q-1+s. All sensors are distinct nonzero linear forms, so each yields one uniform bit, any pair yields two independent bits, and the full menu determines X. For any k<=2s the maximum entropy achievable by k queries is k in either menu, by choosing independent vectors. No implication that all higher-order statistics are equal.

A's number of nonzero targets of weight at most 2 is (s+1)q-1+binom(s,2): all nonzero W, s cosets e_i+W, and sums e_i+e_j. In B, the q graph points including zero have distinct unordered pair sums: for distinct x,y, a=x+y!=0, b=x^3+y^3=a^3+a xy, hence the product xy is determined and the two roots are determined as an unordered pair. Thus at least q(q-1)/2 targets have weight <=2. The ratio grows as Omega(2^s/s). The graph of a binary APN function is a classical Sidon construction, e.g. https://www.sciencedirect.com/science/article/pii/S0097316525001244.

## Construction 2: stronger elementary block example

For s>=2, use the same n=2s and q=2^s, both menus size 2(q-1). Menu B is the union of the nonzero vectors of two complementary s-dimensional subspaces. Any target can be reconstructed in at most two measurements; w_B(g) counts its nonzero blocks. Its uniform nonzero mean is 2q/(q+1).

Menu A: take W of dimension s+1, remove s distinct nonzero nonbasis vectors, retain all other nonzero vectors, and add the s-1 complementary coordinate axes. There are enough nonbasis vectors for s>=2. A spans all n dimensions and has size 2q-1-s+s-1=2(q-1). All single/pair information statistics, total accessible entropy and maximal k-query information-gain curves match B. Its W portion (including zero) has more than half of W, so every removed vector is a sum of two retained nonzero vectors. For g=(u,v), w_A(g)=wt(v)+cost(u), with cost 0 at zero, 2 at removed vectors, 1 elsewhere. In particular worst case is s+1, vs 2 for B. Mean conditioned on nonzero is

E w_A = [(s-1)q^2/2 + (2q-1+s)q/2]/(q^2-1).

The number of nonzero targets resolvable in two queries is

(2q-1)+(s-1)(2q-s)+binom(s-1,2) = 2sq-1-(s-1)(s+2)/2.

Its fraction vanishes as O(s/2^s), while B covers all targets. The mean cost ratio grows linearly in s. These are deliberate constructed examples, not empirical evidence of learning superiority. The direct sum of block codes is classical.

## Executed verification

check.py: enumerated distinct sums and spanning menus for s=2..10, exact cover counts and (through s=8) mean query distances; independently compared the span criterion with an exhaustive adaptive binary decision-tree optimizer on 72 seeded small menus and 2,400 target-budget pairs. blocks.py: exhaustive target distance distributions for both block menus for s=2..8, verified the count, mean and maximum formulas. See results.txt and blocks_results.txt. Standard library only. No LLMs or neural networks were trained; no measured wall-clock advantage claimed.

## Verdict

The separation is mathematically exact in its model but the optimization object is already known. A target-aware optimal planner can exploit either menu and attain the exact frontier; no proposed new learning rule is needed. Reject this as a new universal intelligence mechanism. Do not spend on a large empirical study just to reproduce the separation. The only useful next test is application-specific: does an independently measured future correction-access cost predict failures in real agents beyond task-oriented planning and existing observability/certification methods? This is an empirical question with no demonstrated novelty or answer yet. Require matched total resources, held-out interventions, and strong baselines. No claims about consciousness or metaphysics.

Prior art checked: Jin et al. 2020 reward-free exploration https://proceedings.mlr.press/v119/jin20d.html ; active learning under model uncertainty https://aiche.onlinelibrary.wiley.com/doi/10.1002/aic.16180 ; task-directed sensing https://journals.sagepub.com/doi/10.1177/027836499101000401 ; task-oriented active sensing https://pmc.ncbi.nlm.nih.gov/articles/PMC6857841/ ; reversibility-aware RL https://papers.neurips.cc/paper_files/paper/2021/hash/0e98aeeb54acf612b9eb4e48a269814c-Abstract.html . Search is targeted, not a systematic review.
