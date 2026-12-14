
**EpileptorRestingState**

Epileptor Resting-State (ERS) is an extension of the phenomenological neural mass model of Epileptor5D, tuned to express regionally specific physiological oscillations in addition to the epileptiform discharges (Courtiol et al., 2020). This extension was made using the Generic 2-dimensional Oscillator model (parametrized close to a supercritical Hopf Bifurcation) (Sanz-Leon et al., 2013, 2015) to reproduce the spontaneous local field potential-like signal.
        
This model, its motivation and derivation can be found in the published article (Courtiol et al., 2020).

type: phenomenological; system: continuous; autonomous: True; modes: 1; state variables: 8; parameters: 28; derived variables: 5.

**State Equations**

$$
\begin{aligned}
\dot{g} &= tt \left(0.001 x_{1} - 0.01 g\right) \\[0.6em]
\dot{x}_{1} &= tt \left(Iext + y_{1} - z + Kvf c_{glob0} + c_{local} x_{1} + x_{1} x1cond\right) \\[0.6em]
\dot{x}_{2} &= tt \left(1.05 + Iext_{2} + x_{2} - y_{2} - x_{2}^{3} - 0.3 z + Kf c_{glob1} + bb g\right) \\[0.6em]
\dot{x}_{rs} &= d_{rs} \tau_{rs} \left(lc_{1} + I_{rs} \gamma_{rs} + \alpha_{rs} y_{rs} + e_{rs} x_{rs}^{2} - f_{rs} x_{rs}^{3} + K_{rs} c_{glob2} \gamma_{rs}\right) \\[0.6em]
\dot{y}_{1} &= tt \left(c - y_{1} - d x_{1}^{2}\right) \\[0.6em]
\dot{y}_{2} &= \frac{tt \left(y2cond - y_{2}\right)}{\tau} \\[0.6em]
\dot{y}_{rs} &= \frac{d_{rs} \left(a_{rs} + b_{rs} x_{rs} - \beta_{rs} y_{rs}\right)}{\tau_{rs}} \\[0.6em]
\dot{z} &= r tt \left(zcond - z - 4 x_{0} + 4 x_{1} + Ks c_{glob0}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
lc_{1} &= c_{local} x_{rs} \\
output &= p \left(x_{2} - x_{1}\right) + x_{rs} \left(1 - p\right) \\
x1cond &= \begin{cases} b x_{1} - a x_{1}^{2} & \text{for}\: x_{1} < 0 \\slope - x_{2} + 0.6 \left(-4 + z\right)^{2} & \text{otherwise} \end{cases} \\
y2cond &= \begin{cases} 0 & \text{for}\: x_{2} < -0.25 \\aa \left(0.25 + x_{2}\right) & \text{otherwise} \end{cases} \\
zcond &= \begin{cases} - 0.1 z^{7} & \text{for}\: z < 0 \\0 & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:----------------|:-----------------|
| $g$ | 0.1 | differential (order 1) | [-1, 1] | recorded |
| $x_{1}$ | 0.1 | differential (order 1) | [-1.8, -1.4] | coupling, recorded |
| $x_{2}$ | 0.1 | differential (order 1) | [-1.1, -0.9] | coupling, recorded |
| $x_{rs}$ | 0.1 | differential (order 1) | [-2, 4] | coupling, recorded |
| $y_{1}$ | 0.1 | differential (order 1) | [-15, -10] | recorded |
| $y_{2}$ | 0.1 | differential (order 1) | [0.001, 0.01] | recorded |
| $y_{rs}$ | 0.1 | differential (order 1) | [-6, 6] | recorded |
| $z$ | 0.1 | differential (order 1) | [3.6, 4] | recorded |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:-----------------------|:-------------------------------------------|
| $I_{rs}$ | 0 | [-5, 5], step=0.01 | External input current to the third population (x_rs, y_rs) |
| $Iext_{2}$ | 0.45 | [0, 1], step=0.05 | External input current to the second population (x2, y2) |
| $Iext$ | 3.1 | [1.5, 5], step=0.1 | External input current to the first population (x1, y1) |
| $K_{rs}$ | 1 | [0, 10], step=0.001 | Coupling scaling on a fast time scale |
| $Kf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a fast time scale |
| $Ks$ | 0 | [-4, 4], step=0.1 | Permittivity coupling, that is from the very fast time scale         toward the slow time scale |
| $Kvf$ | 0 | [0, 4], step=0.5 | Coupling scaling on a very fast time scale |
| $a$ | 1 |  | Coefficient of the cubic term in the first state-variable x1 |
| $a_{rs}$ | -2 | [-5, 5], step=0.01 | Vertical shift of the configurable nullcline         in the state-variable y_rs |
| $aa$ | 6 |  | Linear coefficient in the fifth state-variable y2 |
| $\alpha_{rs}$ | 1 | [-5, 5], step=0.0001 | Constant parameter to scale the rate of feedback from the         slow variable y_rs to the fast variable x_rs |
| $b$ | 3 |  | Coefficient of the squared term in the first state-variable x1 |
| $b_{rs}$ | -10 | [-20, 15], step=0.01 | Linear coefficient of the state-variable y_rs |
| $bb$ | 2 |  | Linear coefficient of lowpass excitatory coupling in the fourth         state-variable x2 |
| $\beta_{rs}$ | 1 | [-5, 5], step=0.0001 | Constant parameter to scale the rate of feedback from the         slow variable y_rs to itself |
| $c$ | 1 |  | Additive coefficient for the second state-variable y1,         called :math:'y_{0}' in Jirsa et al |
| $d$ | 5 |  | Coefficient of the squared term in the second state-variable y1 |
| $d_{rs}$ | 0.02 | [0.0001, 1], step=0.0001 | Temporal scaling of the whole third system (x_rs, y_rs) |
| $e_{rs}$ | 3 | [-5, 5], step=0.0001 | Coefficient of the squared term in the sixth state-variable x_rs |
| $f_{rs}$ | 1 | [-5, 5], step=0.0001 | Coefficient of the cubic term in the sixth state-variable x_rs |
| $\gamma_{rs}$ | 1 | [-1, 1], step=0.1 | Constant parameter to reproduce FHN dynamics where         excitatory input currents are negative |
| $p$ | 0 | [-1, 1], step=0.1 | Linear coefficient |
| $r$ | 0.0003 | [0, 0.001], step=5e-5 | Temporal scaling in the third state-variable z,         called :math:'1/	au_{0}' in Jirsa et al |
| $slope$ | 0 | [-16, 6], step=0.1 | Linear coefficient in the first state-variable x1 |
| $\tau$ | 10 |  | Temporal scaling coefficient in the fifth state-variable y2 |
| $\tau_{rs}$ | 1 | [1, 5], step=0.01 | Temporal scaling coefficient in the third population (x_rs, y_rs) |
| $tt$ | 1 | [0.001, 10], step=0.001 | Time scaling of the Epileptor |
| $x_{0}$ | -1.6 | [-3, -1], step=0.1 | Epileptogenicity parameter |

**Coupling Inputs**

c_glob0, c_glob1, c_glob2, local_coupling

**References**

- Courtiol, J. et al. (2020). The brain resting state: dynamics and models. *Journal of Neuroscience Methods*.
- Jirsa, V. K., Stacey, W. C., Quilichini, P. P., Ivanov, A. I., & Bernard, C. (2014). On the nature of seizure dynamics. *Brain*, *137*(8), 2210–2230. <https://doi.org/10.1093/brain/awu133>
