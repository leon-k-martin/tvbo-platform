
**HodgkinHuxley**

Canonical conductance-based neuron model capturing the biophysical basis of the action potential via voltage-gated sodium and potassium currents and a passive leak. Fast activation/inactivation (m,h) of sodium and slower potassium activation (n) shape spike initiation, refractory period, and repetitive firing under sustained current injection.

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 8; derived variables: 9.

**State Equations**

$$
\begin{aligned}
\dot{V} &= \frac{Iext - gL \left(V - EL\right) - gK n^{4} \left(V - EK\right) - gNa h m^{3} \left(V - ENa\right)}{Cm} \\[0.6em]
\dot{m} &= \alpha_{m} \left(1 - m\right) - \beta_{m} m \\[0.6em]
\dot{h} &= \alpha_{h} \left(1 - h\right) - \beta_{h} h \\[0.6em]
\dot{n} &= \alpha_{n} \left(1 - n\right) - \beta_{n} n
\end{aligned}
$$

where

$$
\begin{aligned}
IK &= gK n^{4} \left(V - EK\right) \\[0.6em]
IL &= gL \left(V - EL\right) \\[0.6em]
INa &= gNa h m^{3} \left(V - ENa\right) \\[0.6em]
\alpha_{h} &= 0.07 e^{- \frac{13}{4} - \frac{V}{20}} \\[0.6em]
\alpha_{m} &= \frac{4 + 0.1 V}{1 - e^{-4 - \frac{V}{10}}} \\[0.6em]
\alpha_{n} &= \frac{0.55 + 0.01 V}{1 - e^{- \frac{11}{2} - \frac{V}{10}}} \\[0.6em]
\beta_{h} &= \frac{1}{1 + e^{- \frac{7}{2} - \frac{V}{10}}} \\[0.6em]
\beta_{m} &= 4 e^{- \frac{65}{18} - \frac{V}{18}} \\[0.6em]
\beta_{n} &= 0.125 e^{- \frac{13}{16} - \frac{V}{80}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Flags |
|:--------|:------------|:---------------------|:--------|
| $V$ | -65 | differential (order 1) | recorded |
| $m$ | 0.0529 | differential (order 1) | recorded |
| $h$ | 0.5961 | differential (order 1) | recorded |
| $n$ | 0.3177 | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Description |
|:--------|--------:|:---------------------------------|
| $Cm$ | 1 | Membrane capacitance (uF/cm^2). |
| $gNa$ | 120 | Maximum sodium conductance. |
| $gK$ | 36 | Maximum potassium conductance. |
| $gL$ | 0.3 | Leak conductance. |
| $ENa$ | 50 | Sodium reversal potential (mV). |
| $EK$ | -77 | Potassium reversal potential (mV). |
| $EL$ | -54.387 | Leak reversal potential (mV). |
| $Iext$ | 10 | External applied current (uA/cm^2). |

**References**

- Hodgkin, A. L., & Huxley, A. F. (1952). A Quantitative Description of Membrane Current and Its Application to Conduction and Excitation in Nerve. *The Journal of Physiology*, *117*(4), 500–544. <https://doi.org/10.1113/jphysiol.1952.sp004764>
