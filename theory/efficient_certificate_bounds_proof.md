# Unimodular coefficient growth with nondominated outcomes

## Exact construction

Let the number of objectives be an integer $p\geq3$ and let the integer difference bound satisfy $B\geq1$. Take the finite feasible set $X=\{x^0,x^1,\ldots,x^p\}$, put $F(x^0)=0$ and let the alternative objective vectors be the columns of $C\in\mathbb Z^{p\times p}$ defined by

$$C_{i,i}=B,\qquad C_{i,i+1}=-1\quad(1\leq i<p),$$

$$C_{p,1}=-1,\qquad C_{p,p-1}=-B,\qquad C_{p,p}=1,$$

with every other entry zero. The indices in the final row are distinct because $p\geq3$. Every entry has absolute value at most $B$.

All $p+1$ outcomes are mutually nondominated. Every alternative column has both a positive and a negative entry, so it is incomparable with zero. For different alternative columns $j$ and $k$, column $j$ is positive in row $j$ and column $k$ is non-positive there, while column $k$ is positive in row $k$ and column $j$ is non-positive there. Neither can dominate the other. In particular, the zero-outcome candidate is Pareto efficient.

## Minimum coefficients and mass

Suppose a non-negative integer vector $a$ certifies unsupportedness, so $Ca\leq-\mathbf1$. Put $h=a_p-Ba_{p-1}$. The final two inequalities give

$$h\geq1,\qquad h\leq a_1-1,$$

and therefore $a_1\geq2$. The first $p-1$ inequalities give

$$a_{i+1}\geq Ba_i+1\quad(1\leq i<p).$$

Consequently every coefficient satisfies

$$a_i\geq t_i(B):=2B^{i-1}+\sum_{j=0}^{i-2}B^j,$$

where the sum is empty for $i=1$. The vector $a^*=(t_1(B),\ldots,t_p(B))$ attains these bounds simultaneously. Its first $p-1$ coordinate sums equal $-1$. Its final coordinate sum equals $-a_1^*+h=-2+1=-1$. Thus $Ca^*=-\mathbf1$.

The exact minimum mass is

$$A_{\min}(p,B)=\sum_{i=1}^{p}t_i(B)=\sum_{j=0}^{p-1}(p+1-j)B^j.$$

The exact minimum possible largest coefficient is $t_p(B)$. Every certificate uses all $p$ alternatives. The attaining certificate is primitive because $a_1^*=2$ and $a_2^*=2B+1$ are coprime. For fixed $p$, both the minimum mass and the minimum largest coefficient grow as $\Theta(B^{p-1})$. Hence that exponent is necessary even when every feasible outcome is nondominated. This does not assert attainment of the dimension-dependent constant in a general upper bound.

Adding the penultimate row of $C$ to its last row leaves only $-1$ in the first position of the final row. Expansion along that row gives $\det C=-1$. The growing coefficients therefore occur even for a unimodular difference matrix. A small basis determinant does not bound its replacement minors or the entries of its inverse. The minimum-mass proof above uses the inequalities directly and does not rely on that determinant observation.

## Explicit binary coefficient lists

For a positive integer $a$, write $\operatorname{bits}(a)=\lfloor\log_2a\rfloor+1$. The componentwise lower bounds give

$$\sum_{i=1}^{p}\operatorname{bits}(a_i)\geq\sum_{i=1}^{p}\bigl(\lfloor(i-1)\log_2B\rfloor+2\bigr),$$

because $a_i\geq2B^{i-1}$. The right-hand side is $\Omega(p^2\log B)$ for $p\geq3$, $B\geq2$. The exact minimum bit count under this explicit-list convention is $\sum_i\operatorname{bits}(t_i(B))$, attained by $a^*$.

This establishes necessity of the corresponding coefficient-list contribution to an encoding upper bound. It does not establish a lower bound for compressed coefficient descriptions, separately encoded decisions or the $p^2\log p$ part of a general upper bound. The validation program computes the displayed lower bound as the sum of $1+\operatorname{bits}(B^{i-1})$, using integer `bit_length()` without floating-point logarithms.

## Relation to a chain construction and validity limits

The first $p-1$ rows are chain inequalities. Replacing a final inequality $-a_1\leq-1$ by $-a_1-Ba_{p-1}+a_p\leq-1$ gives the final alternative a positive coordinate and forces $a_1\geq2$. The new final row equals the old final row minus the old penultimate row. This describes the matrix construction; it does not claim that subtracting inequalities preserves arbitrary feasible systems.

The requirement $p\geq3$ is essential for the matrix as written: at $p=2$ the first and penultimate positions overlap. The bi-objective case has a separate exact analysis. At $B=1$ the present higher-dimensional construction remains valid, with coefficients $2,3,\ldots,p+1$ and minimum mass $p(p+3)/2$.

## Interpretation of the finite validation

The accompanying standard-library script checks integer coordinate sums, coefficient mass, primitivity, pairwise nondomination, determinant and binary lengths for $p=3,\ldots,12$, $B=1,\ldots,25$. A separate exhaustive procedure enumerates non-negative coefficient vectors by increasing mass for six small instances. Zero coefficients are allowed in that search, so mandatory use of every alternative is not assumed in advance.

These computations supplement the written proof. They do not prove the unbounded parameter claim, constitute formal verification, establish priority relative to the literature or represent independent-machine replication.
