
**StefanescuJirsa2D**

Reduced set of FitzHugh-Nagumo oscillators (Stefanescu & Jirsa 2008). A low-dimensional description of globally coupled heterogeneous excitatory and inhibitory FitzHugh-Nagumo populations. The reduction projects an infinite population onto `number_of_modes` modes and yields per-mode scalar state variables (xi, eta) for the excitatory and (alpha, beta) for the inhibitory subnetwork. The mode-coupling matrices Aik, Bik, Cik and the per-mode inputs IE_i, II_i, m_i, n_i, e_i, f_i are derived offline by Gaussian quadrature over the heterogeneity distribution N(mu, sigma^2); see TVB reference implementation `tvb.simulator.models.stefanescu_jirsa.ReducedSetFitzHughNagumo`.

type: neural_mass; system: continuous; autonomous: True; modes: 3; state variables: 4; parameters: 8; derived variables: 9.

**State Equations**

$$
\begin{aligned}
\dot{\xi} &= K_{11} \left(- \xi + Aik \xi\right) + \tau \left(IE_{i} + c_{glob} + c_{local} \xi\right) + \tau \left(\xi - \eta - \frac{e_{i} \xi^{3}}{3}\right) - K_{12} \left(- \xi + Bik \alpha\right) \\[0.6em]
\dot{\eta} &= \frac{m_{i} + \xi - b \eta}{\tau} \\[0.6em]
\dot{\alpha} &= K_{21} \left(- \alpha + Cik \xi\right) + \tau \left(II_{i} + c_{glob} + c_{local} \xi\right) + \tau \left(\alpha - \beta - \frac{f_{i} \alpha^{3}}{3}\right) \\[0.6em]
\dot{\beta} &= \frac{\alpha + n_{i} - b \beta}{\tau}
\end{aligned}
$$

where

$$
\begin{aligned}
Aik &= 0.5 \\
Bik &= 0.5 \\
Cik &= 0.5 \\
e_{i} &= 1 \\
f_{i} &= 1 \\
IE_{i} &= 0 \\
II_{i} &= 0 \\
m_{i} &= a \\
n_{i} &= a
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $\xi$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded | Excitatory fast variable (per mode). |
| $\eta$ | 0.1 | differential (order 1) | [-3, 3] |  | Excitatory slow recovery variable (per mode). |
| $\alpha$ | 0.1 | differential (order 1) | [-4, 4] | coupling, recorded | Inhibitory fast variable (per mode). |
| $\beta$ | 0.1 | differential (order 1) | [-3, 3] |  | Inhibitory slow recovery variable (per mode). |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:--------|--------:|:--------------------|:-------------------------------------------|
| $\tau$ | 3 | [1.5, 4.5], step=0.01 | Timescale separation |
| $a$ | 0.45 | [0, 1], step=0.01 | Heterogeneity scale parameter entering the m_i, n_i offsets. |
| $b$ | 0.9 | [0, 1], step=0.01 | FitzHugh-Nagumo recovery decay rate. |
| $K_{11}$ | 0.5 | [0, 1], step=0.01 | Internal coupling, excitatory to excitatory. |
| $K_{12}$ | 0.15 | [0, 1], step=0.01 | Internal coupling, inhibitory to excitatory. |
| $K_{21}$ | 0.15 | [0, 1], step=0.01 | Internal coupling, excitatory to inhibitory. |
| $\sigma$ | 0.35 | [0, 1], step=0.01 | Standard deviation of the Gaussian heterogeneity distribution. |
| $\mu$ | 0 | [0, 1], step=0.01 | Mean of the Gaussian heterogeneity distribution. |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Citation key 'StefanescuJirsa2008' not found.
