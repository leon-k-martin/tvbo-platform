
**KIonEx**

It describes the mean-field activity of a population of Hodgkin-Huxley-type neurons (Depannemaker et al 2022) linking the slow fluctuations of intra- and extra-cellular potassium ion concentrations to the mean membrane potential, and the synaptic input to the population firing rate. The model is derived as the mathematical limit of an infinite number of all-to-all coupled neurons, resulting in 5 state variables: :math:`x` represents a phenomenological variable connected to the firing rate, :math:`V` represent the average membrane potential, :math:`n` represents the gating variable for potassium K, :math:`\Delta K_{int}` represent the intracellular potassium concentration, :math:`K_g` represents the extracellular potassium buffering by the external bath """

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 5; parameters: 38; derived variables: 19.

**State Equations**

$$
\begin{aligned}
\dot{DKi} &= - \frac{\gamma \left(I_{K} - 2 I_{pump}\right)}{w_{i}} \\[0.6em]
\dot{Kg} &= \epsilon \left(K_{bath} - K_{o}\right) \\[0.6em]
\dot{V} &= Vcond \\[0.6em]
\dot{n} &= \frac{ninf - n}{\tau_{n}} \\[0.6em]
\dot{x} &= xcond
\end{aligned}
$$

where

$$
\begin{aligned}
DNa_{i} &= - DKi \\[0.6em]
I_{Cl} &= g_{Cl} \left(V + 26.64 \log{\left(\frac{Cl_{o0}}{Cl_{i0}} \right)}\right) \\[0.6em]
K_{i} &= DKi + K_{i0} \\[0.6em]
\beta &= \frac{w_{i}}{w_{o}} \\[0.6em]
h &= 1.1 - \frac{1}{1 + 24.5325301971094 e^{- 8 n}} \\[0.6em]
minf &= \frac{1}{1 + e^{\frac{Cmna - V}{DCmna}}} \\[0.6em]
ninf &= \frac{1}{1 + e^{\frac{Cnk - V}{DCnk}}} \\[0.6em]
r &= \frac{R_{minus} x}{\pi} \\[0.6em]
DK_{o} &= - DKi \beta \\[0.6em]
DNa_{o} &= - DNa_{i} \beta \\[0.6em]
Na_{i} &= DNa_{i} + Na_{i0} \\[0.6em]
xcond &= \begin{cases} \Delta - J r x + 2 R_{minus} x \left(V - c_{minus}\right) & \text{for}\: V \leq Vstar \\\Delta - J r x + 2 R_{plus} x \left(V - c_{plus}\right) & \text{otherwise} \end{cases} \\[0.6em]
K_{o} &= DK_{o} + K_{o0} + Kg \\[0.6em]
Na_{o} &= DNa_{o} + Na_{o0} \\[0.6em]
I_{K} &= \left(V - 26.64 \log{\left(\frac{K_{o}}{K_{i}} \right)}\right) \left(g_{Kl} + g_{K} n\right) \\[0.6em]
I_{Na} &= \left(V - 26.64 \log{\left(\frac{Na_{o}}{Na_{i}} \right)}\right) \left(g_{Nal} + g_{Na} h minf\right) \\[0.6em]
I_{pump} &= \frac{\rho}{\left(1 + e^{\frac{Ckp - K_{o}}{DCkp}}\right) \left(1 + e^{\frac{Cnap - Na_{i}}{DCnap}}\right)} \\[0.6em]
V_{temp} &= \frac{- I_{Cl} - I_{K} - I_{Na} - I_{pump}}{Cm} \\[0.6em]
Vcond &= \begin{cases} V_{temp} + \eta - R_{minus} x^{2} + \frac{R_{minus} c_{glob} \left(E - V\right)}{\pi} & \text{for}\: V \leq Vstar \\V_{temp} + \eta - R_{plus} x^{2} + \frac{R_{minus} c_{glob} \left(E - V\right)}{\pi} & \text{otherwise} \end{cases}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|
| $DKi$ | 0.1 | differential (order 1) | [-100, inf]; enforce=clamp; Uniform [-10, 0] axis=space | recorded |
| $Kg$ | 0.1 | differential (order 1) | [-100, inf]; enforce=clamp; Uniform [-20, -5] axis=space | recorded |
| $V$ | 0.1 | differential (order 1) | [-500, inf]; enforce=clamp; Uniform [-90, 10] axis=space | recorded |
| $n$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 1] axis=space | recorded |
| $x$ | 0.1 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0, 1] axis=space | coupling, recorded |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:----------------------------|:----------------------------------------|
| $Cm$ | 1 |  | [0.5, 1.5], step=0.1 | membrane capacitance |
| $\Delta$ | 1 |  | [0, 10], step=0.01 | HWHM heterogeneous noise |
| $E$ | 0 |  | [-80, 0], step=0.5 | Reversal Potential |
| $J$ | 0.1 |  | [0.001, 40], step=0.01 | Mean Synaptic weight |
| $K_{bath}$ | 5.5 |  | [3, 40], step=0.25 | Potassium concentration in bath |
| $R_{minus}$ | 0.5 |  | [0.0001, 5], step=0.01 | curvature left parabola |
| $R_{plus}$ | -0.5 |  | [-5, -0.0001], step=0.01 | curvature right parabola |
| $Vstar$ | -31 |  | [-55, -15], step=0.5 | x-coordinate meeting point of parabolas |
| $c_{minus}$ | -40 |  | [-100, -10], step=0.5 | x-coordinate left parabola |
| $c_{plus}$ | -20 |  | [-80, 0], step=0.5 | x-coordinate right parabola |
| $\epsilon$ | 0.001 |  | [0.0005, 0.0015], step=0.0001 | diffusion rate |
| $\eta$ | 0 |  | [-10, 10], step=0.1 | Mean heterogeneous noise |
| $\gamma$ | 0.04 |  | [0.02, 0.06], step=0.005 | conversion factor |
| $\tau_{n}$ | 4 |  | [2, 6], step=0.5 | time constant of gating variable |
| $Chn$ | 0.4 |  | [0.4, 0.4], step=0 |  |
| $Ckp$ | 5.5 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [5.5, 5.5], step=0 |  |
| $Cl_{i0}$ | 5 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [5, 5], step=0 | initial concentration of intracellular Cl |
| $Cl_{o0}$ | 112 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [112, 112], step=0 | initial concentration of extracellular Cl |
| $Cmna$ | -24 | $\mathrm{mV}$ | [-24, -24], step=0 |  |
| $Cnap$ | 21 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [21, 21], step=0 |  |
| $Cnk$ | -19 | $\mathrm{mV}$ | [-19, -19], step=0 |  |
| $DChn$ | -8 |  | [-8, -8], step=0 |  |
| $DCkp$ | 1 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [1, 1], step=0 |  |
| $DCmna$ | 12 | $\mathrm{mV}$ | [12, 12], step=0 |  |
| $DCnap$ | 2 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [2, 2], step=0 |  |
| $DCnk$ | 18 | $\mathrm{mV}$ | [18, 18], step=0 |  |
| $K_{i0}$ | 130 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [130, 130], step=0 | initial concentration of intracellular K |
| $K_{o0}$ | 4.8 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [4.8, 4.8], step=0 | initial concentration of extracellular K |
| $Na_{i0}$ | 16 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [16, 16], step=0 | initial concentration of intracellular Na |
| $Na_{o0}$ | 138 | $\frac{\mathrm{mol}}{\mathrm{m}^3}$ | [138, 138], step=0 | initial concentration of extracellular Na |
| $g_{Cl}$ | 7.5 | $\mathrm{nS}$ | [7.5, 7.5], step=0 | chloride conductance |
| $g_{K}$ | 22 | $\mathrm{nS}$ | [22, 22], step=0 | maximal potassium conductance |
| $g_{Kl}$ | 0.12 | $\mathrm{nS}$ | [0.12, 0.12], step=0 | potassium leak conductance |
| $g_{Na}$ | 40 | $\mathrm{nS}$ | [40, 40], step=0 | maximal sodiumconductance |
| $g_{Nal}$ | 0.02 | $\mathrm{nS}$ | [0.02, 0.02], step=0 | sodium leak conductance |
| $\rho$ | 250 | $\mathrm{pA}$ | [250, 250], step=0 | maximal Na/K pump current |
| $w_{i}$ | 2160 | $\mathrm{\mu m}^{3}$ | [2160, 2160], step=0 | intracellular volume |
| $w_{o}$ | 720 | $\mathrm{\mu m}^{3}$ | [720, 720], step=0 | extracellular volume |

**Coupling Inputs**

c_glob

**References**

- Bandyopadhyay, S. et al. (2021). K Ion Exchange model reference. *Preprint*.
- Depannemaecker, D. et al. (2023). K Ion Exchange model extensions. *Preprint*.
