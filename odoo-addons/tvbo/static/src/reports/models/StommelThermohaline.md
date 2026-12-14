
**StommelThermohaline**

Two-box thermohaline circulation model capturing temperature (T) and salinity (S) driven density contrasts leading to multiple equilibria in overturning strength.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{T} &= \eta_{1} - T - T \operatorname{abs}{\left(T - S \right)} \\
\dot{S} &= \eta_{2} - S \eta_{3} - S \operatorname{abs}{\left(T - S \right)}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $T$ | 0.3 | differential (order 1) | recorded |
| $S$ | 0.2 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------------------|
| $\eta_{1}$ | 3 | Thermal forcing parameter η₁. |
| $\eta_{2}$ | 1 | Freshwater/salinity source parameter η₂. |
| $\eta_{3}$ | 0.3 | Salinity damping coefficient η₃. |

**References**

- Stommel, H. (1961). Thermohaline convection with two stable regimes of flow. *Tellus*, *13*(2). <https://doi.org/10.1111/j.2153-3490.1961.tb00079.x>
