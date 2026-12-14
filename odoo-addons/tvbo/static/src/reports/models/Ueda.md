
**Ueda**

Classic forced nonlinear oscillator (Ueda system) producing a broken-egg stroboscopic attractor under periodic sampling. Among early documented examples of deterministic chaos in driven oscillatory systems.

type: generic; system: continuous; autonomous: False; modes: 1; state variables: 2; parameters: 2.

**State Equations**

$$
\begin{aligned}
\dot{x} &= v \\
\dot{v} &= - x^{3} + B \cos{\left(t \right)} - k v
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 3 | differential (order 1) | recorded |
| $v$ | 0 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:----------------------------|
| $k$ | 0.1 | Linear damping coefficient k. |
| $B$ | 12 | Forcing amplitude B. |

**References**

- Ruelle, D. (1980). Strange Attractors. *The Mathematical Intelligencer*, *2*(3), 126–137. <https://doi.org/10.1007/BF03024089>
- Ueda, Y. (1979). Randomly Transitional Phenomena in the System Governed by Duffing's Equation. *Journal of Statistical Physics*. <https://doi.org/10.1007/bf01011512>
