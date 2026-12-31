# Why these SAT reductions are difficult for this heuristic

The [encoding](README.md#the-standard-reduction) uses n variable columns followed by m clause columns. Every solution takes exactly one of the two items for each variable. A partial sum that contains both can never become a solution. All digits are nonnegative and even the sum of the entire list generates no decimal carry.

## A necessary condition for a successful greedy scan

Split the variables into two equal groups of r = n/2 variables each, with H holding the more significant columns and L the less significant columns. The five measured values of n are even.

**Every variable in H must appear at least once before any variable in L appears twice.** Otherwise, consider the second appearance of that low variable. Some higher column is still zero. If a duplicate was already accepted the scan has already failed. Otherwise the earlier high columns are at most one, and even adding the low item leaves the sum below target. The scan was forced to accept both low items. The same reasoning applies at the first appearance.

This condition depends only on the permutation and the variable columns. It holds regardless of how many satisfying assignments the formula has.

### An upper bound under ideal uniform shuffling

Imagine assigning independent uniform arrival times in [0,1] to the individual items and sorting them by time. This generates a uniform permutation.

- For one high variable, the probability of at least one appearance by time t is $1-(1-t)^2=2t-t^2$.
- For one low variable, the probability that its second appearance is later than t is $1-t^2$.
- The earliest second appearance among the r low variables therefore has survival function $(1-t^2)^r$ and density $2rt(1-t^2)^{r-1}$.

All r high variables must have arrived by that earliest repeated low variable. Thus the probability p of a greedy hit satisfies

$$
p \le \int_0^1 2rt(1-t^2)^{r-1}(2t-t^2)^r\,dt
   \le r(9/16)^{r-1}.
$$

For the second inequality set $u=t(1-t)\le 1/4$. Then $(1-t^2)(2t-t^2)=u(2+u)\le 9/16$, and the leftover factor $2t-t^2$ is at most one.

For 250 variables, r = 125 and the bound is **1.295 × 10⁻²⁹ per attempt**. The union bound gives at most **1.295 × 10⁻²³** for a million uniform attempts. This is a mathematical bound for uniform permutations. A particular seeded Python run is deterministic. Its actual outcome is measured separately.

## Why the balancing phase cannot rescue these five inputs

The following argument uses the input order in the published reductions. Each literal item is larger than every filler, including the extra item. Every item of a more significant variable is larger than every item of a less significant one. The first half contains n+m items, including both choices for all n variables since m ≥ n.

1. The left side is heavier as long as it holds both choices of the first variable. It sends its minima to the right until only the larger first-variable item remains. This takes n+m−1 moves.
2. After each of the first j variable pairs has been split, the heavier side holds all fillers and both choices for each lower variable. While the next column is unequal, no lower column can change which side is heavier. The algorithm transfers the 2m+1 nonvariable items, the 2(n−j−1) items for less significant variables, then the smaller of the two items for the next variable. The direction alternates.
3. The first moment when every variable has exactly one copy on each side therefore occurs after

$$
n+m-1+\sum_{j=1}^{n-1} \big[2m+1+2(n-j-1)+1\big]
= n^2+(2n-1)m-1
$$

moves. The left side now has the larger item for each odd-numbered variable and the smaller item for each even-numbered variable. There are no ties in these five instances.

4. These variable choices are permanent. Once all variables are split, a side holding no filler can contribute at most 3 to each clause column, below the target of 4. The heavier side must have a filler, so its minimum is always a nonvariable item. No further variable move is possible.

The side without the extra item must encode a satisfying assignment. The only two assignments available after the variables split are the one on the left and its complement. Both violate clauses in each example, as checked by `python -m sat.check`.

| File | Moves until every variable pair splits | Clauses false on left | Clauses false on right |
|---|---:|---:|---:|
| uf20-06.cnf | 3,948 | 14 | 13 |
| uf50-07.cnf | 24,081 | 17 | 26 |
| uf100-04.cnf | 95,569 | 60 | 63 |
| uf200-04.cnf | 383,139 | 94 | 108 |
| uf250-02.cnf | 593,934 | 143 | 142 |

The last two inputs hit the notebook's 100,001-move safety stop before even reaching this split. Extending that cap alone would still leave both assignments unsatisfying. This conclusion concerns this ordering and this balancing rule.
