
**SupHopf**

Supercritical Hopf (SUPH) is an oscillatory/excitable neural mass model that describe the normal form of a supercritical Hopf bifurcation in Cartesian coordinates (Kuznetsov, 2013; Deco et al., 2017). 

This normal form has a supercritical bifurcation at 'a=0' with 'a' the bifurcation parameter in the model. So for 'a < 0', the local dynamics has a stable fixed point and the system corresponds to a damped oscillatory state, whereas for 'a > 0', the local dynamics enters in a stable limit cycle and the system switches to an oscillatory state.

type: generic; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 2; derived variables: 1.

**State Equations**

$$
\begin{aligned}
\dot{x} &= c_{glob0} + lc_{0} + x \left(a - x^{2} - y^{2}\right) - \omega y \\
\dot{y} &= c_{glob1} + \omega x + y \left(a - x^{2} - y^{2}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
lc_{0} &= c_{local} x
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x$ | 0.1 | differential (order 1) | [-5, 5] | coupling, recorded | First state-variable of the Supercritical Hopf model |
| $y$ | 0.1 | differential (order 1) | [-5, 5] | coupling, recorded | Second state-variable of the Supercritical Hopf model |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:---------------------|:--------------------------|
| $a$ | -0.5 | [-10, 10], step=0.01 | Local bifurcation parameter |
| $\omega$ | 1 | [0.05, 630], step=0.01 | Angular frequency |

**Coupling Inputs**

c_glob0, c_glob1, local_coupling

**References**

- Deco, G., Kringelbach, M. L. et al. (2017). The dynamics of resting fluctuations in the brain: metastability and its dynamical cortical core. *Scientific Reports*, *7*, 3095. <https://doi.org/10.1038/s41598-017-03073-5>
