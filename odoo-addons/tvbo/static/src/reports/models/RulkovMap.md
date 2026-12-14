
**RulkovMap**

Two-dimensional phenomenological neuron map capable of spiking and bursting regimes.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
x &= y + \frac{\alpha}{1 + x^{2}} \\[0.6em]
y &= y - \beta - \sigma x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $x$ | 1 | differential (order 1) | recorded |
| $y$ | 1 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $\alpha$ | 4.1 | Nonlinearity parameter α controlling spiking/bursting. |
| $\beta$ | 0.001 | Bias parameter β. |
| $\sigma$ | 0.001 | Coupling parameter σ from fast to slow variable. |

**References**

- Cao, H., & Wu, Y. (2013). Bursting types and stable domains of Rulkov neuron network with mean field coupling. *International Journal of Bifurcation and Chaos*, *23*, 1330041. <https://doi.org/10.1142/s0218127413300413>
- Rulkov, N. F. (2002). Modeling of spiking-bursting neural behavior using two-dimensional map. *Physical Review E*, *65*, 041922. <https://doi.org/10.1103/physreve.65.041922>
- Rulkov, N. F., Sushchik, M. M., Tsimring, L. S., & Abarbanel, H. D. I. (2001). Regularization of Synchronized Chaotic Bursts. *Physical Review Letters*, *86*, 183. <https://doi.org/10.1103/physrevlett.86.183>
