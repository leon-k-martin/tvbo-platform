
**EpileptorCodim3**

The Epileptor codim 3 model is a neural mass model containing two subsystems acting at different timescales. The fast subsystem (x, y) uses the unfolding of a degenerate Takens-Bogdanov bifurcation of codimension 3; the slow subsystem (z) steers the fast one back and forth along a great arc of a sphere, producing bursting behavior. It reproduces almost all classes of bursting predicted for systems with a planar fast subsystem. The default parameters correspond to Hysteresis-Loop burster class c2s (Saddle-Node at onset, Saddle-Homoclinic at offset, branch N=1, with the stabilising modification for negative dstar).

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 3; parameters: 12; derived variables: 12.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - y \\[0.6em]
\dot{y} &= x^{3} - \mu_{1} - \mu_{2} x - y \left(\nu + x^{2} + b x\right) \\[0.6em]
\dot{z} &= - c \left(\sqrt{y^{2} + \left(x - xs\right)^{2}} - dstar + Ks c_{glob} + \begin{cases} \frac{\left(- \frac{1}{2} + z\right)^{7}}{10} & \text{for}\: modification > 0 \\0 & \text{otherwise} \end{cases}\right)
\end{aligned}
$$

where

$$
\begin{aligned}
E_{0} &= \frac{\mu_{2 start}}{\sqrt{\mu_{1 start}^{2} + \mu_{2 start}^{2} + \nu_{start}^{2}}} \\[0.6em]
E_{1} &= - \frac{\mu_{1 start}}{\sqrt{\mu_{1 start}^{2} + \mu_{2 start}^{2} + \nu_{start}^{2}}} \\[0.6em]
E_{2} &= \frac{\nu_{start}}{\sqrt{\mu_{1 start}^{2} + \mu_{2 start}^{2} + \nu_{start}^{2}}} \\[0.6em]
F_{0} &= \frac{\mu_{1 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) + \nu_{start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)}{\sqrt{\left(\mu_{1 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) + \nu_{start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2} + \left(\mu_{2 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) - \nu_{start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right)\right)^{2} + \left(- \mu_{1 start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right) - \mu_{2 start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2}}} \\[0.6em]
F_{1} &= \frac{\mu_{2 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) - \nu_{start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right)}{\sqrt{\left(\mu_{1 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) + \nu_{start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2} + \left(\mu_{2 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) - \nu_{start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right)\right)^{2} + \left(- \mu_{1 start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right) - \mu_{2 start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2}}} \\[0.6em]
F_{2} &= \frac{- \mu_{1 start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right) - \mu_{2 start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)}{\sqrt{\left(\mu_{1 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) + \nu_{start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2} + \left(\mu_{2 start} \left(\mu_{1 start} \mu_{2 stop} - \mu_{1 stop} \mu_{2 start}\right) - \nu_{start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right)\right)^{2} + \left(- \mu_{1 start} \left(\mu_{1 stop} \nu_{start} - \mu_{1 start} \nu_{stop}\right) - \mu_{2 start} \left(\mu_{2 stop} \nu_{start} - \mu_{2 start} \nu_{stop}\right)\right)^{2}}} \\[0.6em]
\mu_{1} &= - R \left(E_{1} \cos{\left(z \right)} + F_{1} \sin{\left(z \right)}\right) \\[0.6em]
\mu_{2} &= R \left(E_{0} \cos{\left(z \right)} + F_{0} \sin{\left(z \right)}\right) \\[0.6em]
\nu &= R \left(E_{2} \cos{\left(z \right)} + F_{2} \sin{\left(z \right)}\right) \\[0.6em]
cardano_{a} &= \frac{\mu_{1}}{2} \\[0.6em]
cardano_{d} &= - \frac{\mu_{2}^{3}}{27} + \frac{\mu_{1}^{2}}{4} \\[0.6em]
xs &= \begin{cases} 2 \sqrt[6]{cardano_{a}^{2} - cardano_{d}} \cos{\left(\frac{\operatorname{atan}_{2}{\left(\sqrt{- cardano_{d}},cardano_{a} \right)}}{3} \right)} & \text{for}\: cardano_{d} < 0 \\\begin{cases} \sqrt[3]{cardano_{a} + \sqrt{cardano_{d}}} & \text{for}\: cardano_{a} + \sqrt{cardano_{d}} \geq 0 \\\frac{\sqrt[3]{\left|{cardano_{a} + \sqrt{cardano_{d}}}\right|}}{2} & \text{otherwise} \end{cases} + \begin{cases} \sqrt[3]{cardano_{a} - \sqrt{cardano_{d}}} & \text{for}\: cardano_{a} - \sqrt{cardano_{d}} \geq 0 \\\frac{\sqrt[3]{\left|{cardano_{a} - \sqrt{cardano_{d}}}\right|}}{2} & \text{otherwise} \end{cases} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x$ | 0.5 | differential (order 1) | [0.4, 0.6] | coupling, recorded | Fast subsystem variable x. |
| $y$ | 0 | differential (order 1) | [-0.1, 0.1] |  | Fast subsystem variable y. |
| $z$ | 0.05 | differential (order 1) | [0, 0.15] | recorded | Slow subsystem variable z steering the fast subsystem along the great arc. |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:-----------|--------:|:----------------|:-------------------------------------------|
| $\mu_{1 start}$ | -0.0228 | [-1, 1] | The bifurcation parameter mu1 at the offset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $\mu_{2 start}$ | 0.3448 | [-1, 1] | The bifurcation parameter mu2 at the offset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $\nu_{start}$ | 0.2014 | [-1, 1] | The bifurcation parameter nu at the offset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $\mu_{1 stop}$ | -0.0746 | [-1, 1] | The bifurcation parameter mu1 at the onset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $\mu_{2 stop}$ | 0.3351 | [-1, 1] | The bifurcation parameter mu2 at the onset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $\nu_{stop}$ | 0.2053 | [-1, 1] | The bifurcation parameter nu at the onset point for the given class, default for class c2s (Saddle-Node at onset and Saddle-Homoclinic at offset). |
| $b$ | 1 |  | Unfolding type of the degenerate Takens-Bogdanov bifurcation, default is a focus type. |
| $R$ | 0.4 | [0, 2.5] | Radius in the unfolding sphere on which the great arc connecting onset and offset points lies. |
| $c$ | 0.001 | [0, 0.01] | Speed of the slow variable z. |
| $dstar$ | 0.3 | [-0.1, 0.5] | Threshold for the inversion of the slow variable z. |
| $Ks$ | 0 |  | Slow permittivity coupling strength, the default of zero is no coupling. |
| $modification$ | 1 |  | Toggle the +0.1*(z-0.5)^7 stabilising term in z_dot: >0 (True, default) includes it, 0 (False) omits it. |

**Coupling Inputs**

c_glob

**References**

- Citation key 'Saggio2017' not found.
