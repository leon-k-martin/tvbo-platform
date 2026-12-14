
**CoupledStandardMaps3**

Three coupled Chirikov standard maps with nearest-neighbor coupling on a ring. This explicit unrolled form avoids symbolic indices by naming each (θ_i, p_i) pair.

type: generic; system: discrete; autonomous: True; modes: 1; state variables: 6; parameters: 4.

**State Equations**

$$
\begin{aligned}
\theta_{0} &= \left(p_{0} + \theta_{0} + k_{0} \sin{\left(\theta_{0} \right)} - \Gamma \left(- \sin{\left(\theta_{0} - \theta_{1} \right)} - \sin{\left(\theta_{0} - \theta_{2} \right)}\right)\right) \bmod 2 \pi \\
p_{0} &= \left(p_{0} + k_{0} \sin{\left(\theta_{0} \right)} - \Gamma \left(- \sin{\left(\theta_{0} - \theta_{1} \right)} - \sin{\left(\theta_{0} - \theta_{2} \right)}\right)\right) \bmod 2 \pi \\
\theta_{1} &= \left(p_{1} + \theta_{1} + k_{1} \sin{\left(\theta_{1} \right)} - \Gamma \left(- \sin{\left(\theta_{1} - \theta_{2} \right)} + \sin{\left(\theta_{0} - \theta_{1} \right)}\right)\right) \bmod 2 \pi \\
p_{1} &= \left(p_{1} + k_{1} \sin{\left(\theta_{1} \right)} - \Gamma \left(- \sin{\left(\theta_{1} - \theta_{2} \right)} + \sin{\left(\theta_{0} - \theta_{1} \right)}\right)\right) \bmod 2 \pi \\
\theta_{2} &= \left(p_{2} + \theta_{2} + k_{2} \sin{\left(\theta_{2} \right)} - \Gamma \left(\sin{\left(\theta_{0} - \theta_{2} \right)} + \sin{\left(\theta_{1} - \theta_{2} \right)}\right)\right) \bmod 2 \pi \\
p_{2} &= \left(p_{2} + k_{2} \sin{\left(\theta_{2} \right)} - \Gamma \left(\sin{\left(\theta_{0} - \theta_{2} \right)} + \sin{\left(\theta_{1} - \theta_{2} \right)}\right)\right) \bmod 2 \pi
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags | Description |
|:--------|:------------|:---------------------|:--------|:--------------------------------------|
| $\theta_{0}$ | 0.001 | differential (order 1) | recorded | Angle variable for map 0 on [0, 2π). |
| $p_{0}$ | 0.001 | differential (order 1) | recorded | Momentum variable for map 0 on [0, 2π). |
| $\theta_{1}$ | 0.002 | differential (order 1) | recorded | Angle variable for map 1 on [0, 2π). |
| $p_{1}$ | 0.002 | differential (order 1) | recorded | Momentum variable for map 1 on [0, 2π). |
| $\theta_{2}$ | 0.003 | differential (order 1) | recorded | Angle variable for map 2 on [0, 2π). |
| $p_{2}$ | 0.003 | differential (order 1) | recorded | Momentum variable for map 2 on [0, 2π). |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:-------------------------------------------|
| $k_{0}$ | 1 | Nonlinearity parameter for map 0. |
| $k_{1}$ | 1 | Nonlinearity parameter for map 1. |
| $k_{2}$ | 1 | Nonlinearity parameter for map 2. |
| $\Gamma$ | 1 | Coupling strength Γ among nearest neighbors on a ring. |

**References**

- Kantz, H., & Grassberger, P. (1988). On a Robust Method to Detect Intermittency. *Journal of Physics A: Mathematical and General*, *21*, 127–133.
