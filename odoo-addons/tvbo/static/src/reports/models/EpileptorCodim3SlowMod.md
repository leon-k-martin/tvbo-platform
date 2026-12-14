
**EpileptorCodim3SlowMod**

The Epileptor Codim 3 model with ultra-slow modulation of bursting classes (Saggio et al., 2017). It is a neural mass model containing a fast subsystem (x, y) built from the unfolding of a degenerate Takens-Bogdanov bifurcation of codimension 3 and a slow subsystem (z) that steers the fast one back and forth along a path in parameter space, producing bursting. Two additional ultra-slow state variables (uA, uB) modulate the offset (A) and onset (B) points of the burster along great arcs on a sphere of radius R, allowing the model to switch between different classes of bursters (Hysteresis-Loop bursters c0, c0', c2s, c3s, c4s, c10s, c11s, c2b, c4b, c8b, c14b, c16b as classified in Saggio et al. 2017 Table 2). The bifurcation parameters (mu1, mu2, nu) at the offset (A) and onset (B) points are obtained by parametrising great arcs between the points Ain/Aend and Bin/Bend on the sphere. This capture uses the default branch of the resting state (N = 1) and the default stabilising modification (modification = True).

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 5; parameters: 20; derived variables: 26; derived parameters: 12.

**State Equations**

$$
\begin{aligned}
\dot{x} &= - y \\[0.6em]
\dot{y} &= x^{3} - \mu_{1} - \mu_{2} x - y \left(\nu + x^{2} + b x\right) \\[0.6em]
\dot{z} &= - c \left(\sqrt{y^{2} + \left(x - xs\right)^{2}} - dstar + Ks c_{glob} + \begin{cases} \frac{\left(- \frac{1}{2} + z\right)^{7}}{10} & \text{for}\: modification > 0 \\0 & \text{otherwise} \end{cases}\right) \\[0.6em]
\dot{uA} &= cA \\[0.6em]
\dot{uB} &= cB
\end{aligned}
$$

where

$$
\begin{aligned}
A_{0} &= R \left(G_{0} \cos{\left(uA \right)} + H_{0} \sin{\left(uA \right)}\right) \\[0.6em]
A_{1} &= R \left(G_{1} \cos{\left(uA \right)} + H_{1} \sin{\left(uA \right)}\right) \\[0.6em]
A_{2} &= R \left(G_{2} \cos{\left(uA \right)} + H_{2} \sin{\left(uA \right)}\right) \\[0.6em]
B_{0} &= R \left(L_{0} \cos{\left(uB \right)} + M_{0} \sin{\left(uB \right)}\right) \\[0.6em]
B_{1} &= R \left(L_{1} \cos{\left(uB \right)} + M_{1} \sin{\left(uB \right)}\right) \\[0.6em]
B_{2} &= R \left(L_{2} \cos{\left(uB \right)} + M_{2} \sin{\left(uB \right)}\right) \\[0.6em]
C_{0} &= A_{1} B_{2} - A_{2} B_{1} \\[0.6em]
C_{1} &= A_{2} B_{0} - A_{0} B_{2} \\[0.6em]
C_{2} &= A_{0} B_{1} - A_{1} B_{0} \\[0.6em]
normA &= \sqrt{A_{0}^{2} + A_{1}^{2} + A_{2}^{2}} \\[0.6em]
E_{0} &= \frac{A_{0}}{normA} \\[0.6em]
E_{1} &= \frac{A_{1}}{normA} \\[0.6em]
E_{2} &= \frac{A_{2}}{normA} \\[0.6em]
Fx_{0} &= A_{2} C_{1} - A_{1} C_{2} \\[0.6em]
Fx_{1} &= A_{0} C_{2} - A_{2} C_{0} \\[0.6em]
Fx_{2} &= A_{1} C_{0} - A_{0} C_{1} \\[0.6em]
normF &= \sqrt{Fx_{0}^{2} + Fx_{1}^{2} + Fx_{2}^{2}} \\[0.6em]
F_{0} &= \frac{Fx_{0}}{normF} \\[0.6em]
F_{1} &= \frac{Fx_{1}}{normF} \\[0.6em]
F_{2} &= \frac{Fx_{2}}{normF} \\[0.6em]
\mu_{1} &= - R \left(E_{1} \cos{\left(z \right)} + F_{1} \sin{\left(z \right)}\right) \\[0.6em]
\mu_{2} &= R \left(E_{0} \cos{\left(z \right)} + F_{0} \sin{\left(z \right)}\right) \\[0.6em]
\nu &= R \left(E_{2} \cos{\left(z \right)} + F_{2} \sin{\left(z \right)}\right) \\[0.6em]
disc &= - \frac{\mu_{2}^{3}}{27} + \frac{\mu_{1}^{2}}{4} \\[0.6em]
sqdisc &= \sqrt{\left|{disc}\right|} \\[0.6em]
xs &= \begin{cases} \sqrt[3]{\left|{sqdisc + \frac{\mu_{1}}{2}}\right|} \cos{\left(\frac{\operatorname{atan}_{2}{\left(0,sqdisc + \frac{\mu_{1}}{2} \right)}}{3} \right)} + \sqrt[3]{\left|{\frac{\mu_{1}}{2} - sqdisc}\right|} \cos{\left(\frac{\operatorname{atan}_{2}{\left(0,\frac{\mu_{1}}{2} - sqdisc \right)}}{3} \right)} & \text{for}\: disc \geq 0 \\\sqrt[6]{sqdisc^{2} + \frac{\mu_{1}^{2}}{4}} \cos{\left(\frac{\operatorname{atan}_{2}{\left(sqdisc,\frac{\mu_{1}}{2} \right)}}{3} \right)} + \sqrt[6]{sqdisc^{2} + \frac{\mu_{1}^{2}}{4}} \cos{\left(\frac{\operatorname{atan}_{2}{\left(- sqdisc,\frac{\mu_{1}}{2} \right)}}{3} \right)} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x$ | 0.5 | differential (order 1) | [0.4, 0.6] | coupling, recorded | Fast-subsystem state variable x (membrane-potential-like). |
| $y$ | 0 | differential (order 1) | [-0.1, 0.1] |  | Fast-subsystem state variable y. |
| $z$ | 0.05 | differential (order 1) | [0, 0.1] | recorded | Slow-subsystem permittivity variable z. |
| $uA$ | 0 | differential (order 1) | [0, 0] |  | Ultra-slow modulation of the offset point A along the offset great arc. |
| $uB$ | 0 | differential (order 1) | [0, 0] |  | Ultra-slow modulation of the onset point B along the onset great arc. |

**Parameters**

| Parameter | Value | Domain / sampling | Description |
|:-----------|--------:|:----------------|:-------------------------------------------|
| $\mu_{1 Ain}$ | 0.0549 | [-1, 1] | The bifurcation parameter mu1 at the initial point at bursting offset. |
| $\mu_{2 Ain}$ | 0.2731 | [-1, 1] | The bifurcation parameter mu2 at the initial point at bursting offset. |
| $\nu_{Ain}$ | 0.287 | [-1, 1] | The bifurcation parameter nu at the initial point at bursting offset. |
| $\mu_{1 Bin}$ | -0.0461 | [-1, 1] | The bifurcation parameter mu1 at the initial point at bursting onset. |
| $\mu_{2 Bin}$ | 0.243 | [-1, 1] | The bifurcation parameter mu2 at the initial point at bursting onset. |
| $\nu_{Bin}$ | 0.3144 | [-1, 1] | The bifurcation parameter nu at the initial point at bursting onset. |
| $\mu_{1 Aend}$ | 0.0649 | [-1, 1] | The bifurcation parameter mu1 at the final point at bursting offset. |
| $\mu_{2 Aend}$ | 0.0734 | [-1, 1] | The bifurcation parameter mu2 at the final point at bursting offset. |
| $\nu_{Aend}$ | -0.3878 | [-1, 1] | The bifurcation parameter nu at the final point at bursting offset. |
| $\mu_{1 Bend}$ | 0.0368 | [-1, 1] | The bifurcation parameter mu1 at the final point at bursting onset. |
| $\mu_{2 Bend}$ | -0.0279 | [-1, 1] | The bifurcation parameter mu2 at the final point at bursting onset. |
| $\nu_{Bend}$ | -0.3973 | [-1, 1] | The bifurcation parameter nu at the final point at bursting onset. |
| $b$ | 1 |  | Unfolding type of the degenerate Takens-Bogdanov bifurcation, default is a focus type. |
| $R$ | 0.4 | [0, 2.5] | Radius in unfolding. |
| $c$ | 0.002 | [0, 0.01] | Speed of the slow variable. |
| $cA$ | 0.0001 | [0, 0.001] | Speed of the ultra-slow transition of the initial point. |
| $cB$ | 0.0001 | [0, 0.001] | Speed of the ultra-slow transition of the final point. |
| $dstar$ | 0.3 | [-0.1, 0.5] | Threshold for the inversion of the slow variable. |
| $Ks$ | 0 |  | Slow permittivity coupling strength, the default is no coupling. |
| $modification$ | 1 |  | Toggle the +0.1*(z-0.5)^7 stabilising term in z_dot: >0 (True, default) includes it, 0 (False) omits it. |

**Coupling Inputs**

c_glob

**Derived Parameters**

$$
\begin{aligned}
G_{0} &= \frac{\mu_{2 Ain}}{\sqrt{\mu_{1 Ain}^{2} + \mu_{2 Ain}^{2} + \nu_{Ain}^{2}}} \\[0.6em]
G_{1} &= - \frac{\mu_{1 Ain}}{\sqrt{\mu_{1 Ain}^{2} + \mu_{2 Ain}^{2} + \nu_{Ain}^{2}}} \\[0.6em]
G_{2} &= \frac{\nu_{Ain}}{\sqrt{\mu_{1 Ain}^{2} + \mu_{2 Ain}^{2} + \nu_{Ain}^{2}}} \\[0.6em]
H_{0} &= \frac{\mu_{1 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) + \nu_{Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)}{\sqrt{\left(\mu_{1 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) + \nu_{Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2} + \left(\mu_{2 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) - \nu_{Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right)\right)^{2} + \left(- \mu_{1 Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right) - \mu_{2 Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2}}} \\[0.6em]
H_{1} &= \frac{\mu_{2 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) - \nu_{Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right)}{\sqrt{\left(\mu_{1 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) + \nu_{Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2} + \left(\mu_{2 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) - \nu_{Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right)\right)^{2} + \left(- \mu_{1 Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right) - \mu_{2 Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2}}} \\[0.6em]
H_{2} &= \frac{- \mu_{1 Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right) - \mu_{2 Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)}{\sqrt{\left(\mu_{1 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) + \nu_{Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2} + \left(\mu_{2 Ain} \left(\mu_{1 Ain} \mu_{2 Aend} - \mu_{1 Aend} \mu_{2 Ain}\right) - \nu_{Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right)\right)^{2} + \left(- \mu_{1 Ain} \left(\mu_{1 Aend} \nu_{Ain} - \mu_{1 Ain} \nu_{Aend}\right) - \mu_{2 Ain} \left(\mu_{2 Aend} \nu_{Ain} - \mu_{2 Ain} \nu_{Aend}\right)\right)^{2}}} \\[0.6em]
L_{0} &= \frac{\mu_{2 Bin}}{\sqrt{\mu_{1 Bin}^{2} + \mu_{2 Bin}^{2} + \nu_{Bin}^{2}}} \\[0.6em]
L_{1} &= - \frac{\mu_{1 Bin}}{\sqrt{\mu_{1 Bin}^{2} + \mu_{2 Bin}^{2} + \nu_{Bin}^{2}}} \\[0.6em]
L_{2} &= \frac{\nu_{Bin}}{\sqrt{\mu_{1 Bin}^{2} + \mu_{2 Bin}^{2} + \nu_{Bin}^{2}}} \\[0.6em]
M_{0} &= \frac{\mu_{1 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) + \nu_{Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)}{\sqrt{\left(\mu_{1 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) + \nu_{Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2} + \left(\mu_{2 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) - \nu_{Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right)\right)^{2} + \left(- \mu_{1 Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right) - \mu_{2 Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2}}} \\[0.6em]
M_{1} &= \frac{\mu_{2 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) - \nu_{Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right)}{\sqrt{\left(\mu_{1 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) + \nu_{Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2} + \left(\mu_{2 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) - \nu_{Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right)\right)^{2} + \left(- \mu_{1 Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right) - \mu_{2 Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2}}} \\[0.6em]
M_{2} &= \frac{- \mu_{1 Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right) - \mu_{2 Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)}{\sqrt{\left(\mu_{1 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) + \nu_{Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2} + \left(\mu_{2 Bin} \left(\mu_{1 Bin} \mu_{2 Bend} - \mu_{1 Bend} \mu_{2 Bin}\right) - \nu_{Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right)\right)^{2} + \left(- \mu_{1 Bin} \left(\mu_{1 Bend} \nu_{Bin} - \mu_{1 Bin} \nu_{Bend}\right) - \mu_{2 Bin} \left(\mu_{2 Bend} \nu_{Bin} - \mu_{2 Bin} \nu_{Bend}\right)\right)^{2}}}
\end{aligned}
$$

**References**

- Citation key 'Saggio2017' not found.
