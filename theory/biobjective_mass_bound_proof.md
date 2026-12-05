# Exact worst-case bi-objective mass bound

This elementary proof concerns the exact worst-case mass under the stated integer-difference bound. It makes no claim of priority in the literature.

## Statement

Let $B\geq1$ be an integer. In any finite bi-objective minimisation problem with integer objective differences bounded in absolute value by $B$, every unsupported feasible candidate admits a positive-integer certificate using at most two alternatives and of total mass at most

$$L_2(B):=\max\{2B+1,4B-4\}=\begin{cases}3,&B=1,\\5,&B=2,\\4B-4,&B\geq3.\end{cases}$$

For every integer $B\geq1$, this bound is attained by a problem with just two alternative outcomes. For every $B\geq2$, it is attained with a Pareto-efficient candidate and with all three outcomes nondominated. When $B=1$, no Pareto-efficient candidate can be unsupported under the stated non-negative weight convention.

## Reduction to a crossing pair

Lemma 2.1 supplies a strictly negative convex combination using at most two alternatives. If an alternative is already strictly negative in both coordinates, its coefficient one is a certificate and the claimed bound is immediate.

Otherwise the separating combination must use two alternatives, each with a negative coordinate. Neither can be non-negative in both coordinates: then the other alternative would have to be strictly negative in both coordinates, which has already been excluded. The negative coordinates must be different, because a common non-negative coordinate would prevent strict negativity. After relabelling coordinates and alternatives, therefore, the difference vectors are

$$u=(a,-b),\qquad v=(-c,d),$$

where $0\leq a,d\leq B$, $1\leq b,c\leq B$, and all four entries are integers. Strict separation is equivalent to

$$D:=bc-ad>0.$$

This equivalence also covers $a=0$ or $d=0$: the inequalities for positive coefficients are $a\alpha<c\beta$ and $d\beta<b\alpha$, and they have a common positive ratio exactly when $ad<bc$. The positive integer coefficients

$$\alpha=c+d,\qquad\beta=a+b$$

satisfy $\alpha u+\beta v=(-D,-D)$ and have total mass $S=a+b+c+d\leq4B$.

## The upper bound for $B\geq2$

If $S\leq4B-4$, this certificate proves the result. Suppose instead $S\geq4B-3$. Introduce non-negative integer deficits

$$x=B-a,\quad y=B-b,\quad z=B-c,\quad w=B-d,$$

and put $P=x+w$, $N=y+z$. Then

$$P+N\leq3,\qquad D=B(P-N)+yz-xw.$$

The inequality $D>0$ forces $P>N$. Indeed, if $P=N$, then both are zero or both are one, and $D=0$. If $P<N$, the possibilities are $(P,N)=(0,1),(0,2),(0,3),(1,2)$. For the first three, $D\leq-BN+\lfloor N^2/4\rfloor<0$ because $B\geq2$; for the last, $D\leq-B+1<0$.

It follows that either $N=0$ or $(P,N)=(2,1)$.

**Case $N=0$.** Here $b=c=B$ and at least one of $a,d$ is less than $B$. If both are less, coefficients $(1,1)$ suffice. If $d=B$, choose $(\alpha,\beta)=(B+1,B)$; their coordinate sums are at most $-1$ and equal to $-B$, respectively. If $a=B$, the symmetric choice $(B,B+1)$ works. In all subcases, the mass is at most $2B+1$.

**Case $(P,N)=(2,1)$.** By swapping both objective coordinates and the two alternatives if necessary, suppose $b=B-1$ and $c=B$. Then $a+d=2B-2$, so there are exactly three possibilities. The following coefficients give strict integer negativity:

| $(a,d)$ | Coefficients $(\alpha,\beta)$ | Coordinate sums | Domain |
|---|---|---|---|
| $(B-2,B)$ | $(B-1,B-2)$ | $(-(B-2),-1)$ | $B\geq3$ |
| $(B-2,B)=(0,2)$ | $(3,1)$ | $(-2,-1)$ | $B=2$ |
| $(B-1,B-1)$ | $(B+1,B)$ | $(-1,-(B-1))$ | $B\geq2$ |
| $(B,B-2)$ | $(B-1,B)$ | $(-B,-1)$ | $B\geq2$ |

Every listed coefficient is positive in its stated domain, and every mass is at most $2B+1$. The simultaneous swap preserves the existence and mass of a certificate and simply reverses the two coefficients.

Combining the ordinary mediant case $S\leq4B-4$ with the cases $S\geq4B-3$ yields mass at most $\max\{4B-4,2B+1\}$.

## Boundary case $B=1$

In a crossing pair, $b=c=1$ and $a,d\in\{0,1\}$. Since $ad<1$, the possibilities are $(a,d)=(0,0),(0,1),(1,0)$. Coefficients $(1,1),(2,1),(1,2)$, respectively, give negative sums in both coordinates. Thus mass at most three suffices.

If the zero candidate is Pareto efficient, alternatives with a zero coordinate and a negative coordinate are excluded. The only possible mixed-sign alternatives are $(1,-1)$ and $(-1,1)$, while every other admissible alternative has non-negative coordinate sum. Weights $(1/2,1/2)$ therefore support the candidate. Hence the efficient unsupported subclass is empty at $B=1$.

## Attainment

For $B\geq3$, the existing family

$$u=(B,-(B-1)),\qquad v=(-(B-1),B-2)$$

has minimum mass $4B-4$. In detail, residuals

$$s=(B-1)\beta-B\alpha\geq1,\qquad t=(B-1)\alpha-(B-2)\beta\geq1$$

give

$$\alpha=(B-2)s+(B-1)t,\qquad\beta=(B-1)s+Bt.$$

Thus $\alpha+\beta\geq4B-4$, attained at $s=t=1$. Both alternative vectors have one positive and one negative coordinate, and they are mutually incomparable, so all three outcomes including zero are nondominated.

For $B=2$, use $u=(2,-2)$ and $v=(-2,1)$. Their certificate inequalities give $\beta\geq\alpha+1$ and $\beta\leq2\alpha-1$, so $\alpha\geq2$, $\beta\geq3$ and minimum mass five is attained by $(2,3)$. Again all three outcomes are nondominated.

For $B=1$, use $u=(1,-1)$ and $v=(-1,0)$. Their certificate inequalities require $\alpha\geq1$ and $\beta\geq\alpha+1$, so minimum mass three is attained by $(1,2)$. Here the candidate is dominated, consistently with the preceding boundary analysis.

These are finite explicit outcome sets: take one feasible decision for each of $0,u,v$ and define its objective vector accordingly. Additional outcomes are not required. The upper bound holds for arbitrary numbers of outcomes because Lemma 2.1 reduces every unsupported instance to a pair; the lower examples establish sharpness for the full class.

## Validation and limitation

The accompanying exact-arithmetic program examines all 42,324 crossing pairs for $B=1,\ldots,12$. For each pair it computes the minimum positive-integer certificate mass through a separate search and checks the constructive upper-bound witness. These finite computations support the implementation; the written argument supplies the general proof. A priority claim requires an appropriate literature comparison.


## Minimum mass versus maximum margin

The theorem is an existence and worst-case minimum-mass result. It does not bound every primitive certificate, including every certificate returned by a margin-maximising generator. For $u=(3,-3)$ and $v=(-3,2)$, equalising the two coordinates of a convex combination gives coefficients $(5,6)$, coordinate sums $(-3,-3)$, mass eleven and normalised margin $3/11$. The primitive certificate $(3,4)$ has coordinate sums $(-3,-1)$, mass seven and margin $1/7$.

Seven is the minimum mass: the first inequality forces $\beta\geq\alpha+1$, while the second forces $2\beta\leq3\alpha-1$, giving $\alpha\geq3$ and $\beta\geq4$. Thus maximising normalised margin and minimising integer mass are different objectives. The constructive routine in the validation program provides a witness within $L_2(B)$, but its existence does not silently change a separate generator's output contract.
