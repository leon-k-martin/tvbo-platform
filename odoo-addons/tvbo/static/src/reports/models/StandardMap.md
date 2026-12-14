
**StandardMap**

Chirikov standard map (area-preserving map on the 2-torus). At k≈0.971635 the golden invariant torus breaks. Equations are expressed with modulo 2π on both variables.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 1.

**State Equations**

$$
\begin{aligned}
\theta &= \left(p + \theta + k \sin{\left(\theta \right)}\right) \bmod 2 \pi \\
p &= \left(p + k \sin{\left(\theta \right)}\right) \bmod 2 \pi
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:-----------------------------|
| $\theta$ | 0.0012 | differential (order 1) | recorded | Angle variable on [0, 2π). |
| $p$ | 0.0088 | differential (order 1) | recorded | Conjugate momentum on [0, 2π). |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $k$ | 0.9716 | Nonlinearity parameter controlling torus breakup. |

**References**

- Chirikov, B. V. (1969). Research concerning the theory of nonlinear resonance.
- Greene, J. M. (1979). A Method for Determining a Stochastic Transition. *Journal of Mathematical Physics*, *20*, 1183–1201. <https://doi.org/10.1201/9781003069515-23>
