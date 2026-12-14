
**MannevilleSimpleMap**

Simple intermittency map x_{n+1} = [(1+ε)x_n + (1-ε)x_n^2] mod 1, used to illustrate bursts separated by quiescent phases.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 1; parameters: 1.

**State Equations**

$$
\begin{aligned}
x &= \left(x \left(1 + \epsilon\right) + x^{2} \left(1 - \epsilon\right)\right) \bmod 1
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 0.4 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-----------------------|
| $\epsilon$ | 0.1 | Intermittency control ε. |

**References**

- Manneville, P. (1980). Intermittency, self-similarity and 1/f spectrum in dissipative dynamical systems. *Journal de Physique*, *41*(11), 1235–1243. <https://doi.org/10.1051/jphys:0198000410110123500>
