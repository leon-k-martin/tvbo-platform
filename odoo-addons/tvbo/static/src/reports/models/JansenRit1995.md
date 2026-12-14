
**JansenRit1995**

Lumped-parameter cortical column model with three neural populations: pyramidal cells, excitatory interneurons, and inhibitory interneurons. Each population is modeled by a PSP block (2nd-order linear filter) and a sigmoidal potential-to-firing-rate transformation. The model produces EEG-like output as the pyramidal PSP difference v_pyr = y1 - y2. Based on Lopes da Silva et al. (1974, 1976) and Jansen et al. (1993). This is the single-column model of Jansen & Rit (1995), Biol. Cybern. 73, 357-366: Eq. 3 (sigmoid), Eq. 6 (6 state ODEs), derived Eq. 16 (C→C1-C4). For coupled-column experiments, the coupling input c_intercolumn evaluates to zero when no network is active. For delayed experiments, use JansenRit1995_Delayed (derived model in study YAML).

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 6; parameters: 9; derived variables: 1; derived parameters: 4; functions: 1.

**State Equations**

$$
\begin{aligned}
\dot{y}_{0} &= y_{3} \\
\dot{y}_{3} &= - y_{0} a^{2} - 2 a y_{3} + A a \operatorname{Sigm}{\left(y_{1} - y_{2} \right)} \\
\dot{y}_{1} &= y_{4} \\
\dot{y}_{4} &= - y_{1} a^{2} - 2 a y_{4} + A a \left(c_{intercolumn} + p + C_{2} \operatorname{Sigm}{\left(C_{1} y_{0} \right)}\right) \\
\dot{y}_{2} &= y_{5} \\
\dot{y}_{5} &= - y_{2} b^{2} - 2 b y_{5} + B C_{4} b \operatorname{Sigm}{\left(C_{3} y_{0} \right)}
\end{aligned}
$$

where

$$
\begin{aligned}
v_{pyr} &= y_{1} - y_{2}
\end{aligned}
$$

with

$$
\begin{aligned}
\operatorname{Sigm}{\left(v \right)} &= \frac{2 e_{0}}{1 + e^{r \left(v_{0} - v\right)}}
\end{aligned}
$$

**State Variables**

| Variable | Unit | Equation | Flags |
|:--------|:--------|:---------------------|:-----------------|
| $y_{0}$ | $\mathrm{mV}$ | differential (order 1) | recorded |
| $y_{3}$ | $\frac{\mathrm{mV}}{\mathrm{s}}$ | differential (order 1) | recorded |
| $y_{1}$ | $\mathrm{mV}$ | differential (order 1) | recorded |
| $y_{4}$ | $\frac{\mathrm{mV}}{\mathrm{s}}$ | differential (order 1) | coupling, recorded |
| $y_{2}$ | $\mathrm{mV}$ | differential (order 1) | recorded |
| $y_{5}$ | $\frac{\mathrm{mV}}{\mathrm{s}}$ | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Unit | Description |
|:--------|--------:|:--------|:-------------------------------------------|
| $A$ | 3.25 | $\mathrm{mV}$ | Maximum amplitude of excitatory PSP (EPSP) |
| $B$ | 22 | $\mathrm{mV}$ | Maximum amplitude of inhibitory PSP (IPSP) |
| $C$ | 135 |  | Lumped connectivity constant (C = C1) |
| $a$ | 100 | $\mathrm{s}^{-1}$ | Reciprocal of EPSP time constant |
| $b$ | 50 | $\mathrm{s}^{-1}$ | Reciprocal of IPSP time constant |
| $v_{0}$ | 6 | $\mathrm{mV}$ | PSP for 50% firing rate (sigmoid midpoint) |
| $e_{0}$ | 2.5 | $\mathrm{s}^{-1}$ | Half of maximum firing rate (2*e0 = max rate) |
| $r$ | 0.56 | $\mathrm{mV}^{-1}$ | Steepness of sigmoid transformation |
| $p$ | 220 | $\mathrm{s}^{-1}$ | Mean external input (afferent pulse density) |

**Coupling Inputs**

| Input | Description |
|:-----------|:-------------------------------------------|
| c_intercolumn | Inter-column coupling input to the excitatory (pyramidal) population. Evaluates to zero for single-column experiments (no network active). For non-delayed coupling: receives linear v_pyr signal. For delayed coupling: receives z0 (delayed EPSP filter output). |

**Derived Parameters**

$$
\begin{aligned}
C_{1} &= C \\
C_{2} &= 0.8 C \\
C_{3} &= 0.25 C \\
C_{4} &= 0.25 C
\end{aligned}
$$

**References**

- Jansen, B. H., & Rit, V. G. (1995). Electroencephalogram and visual evoked potential generation in a mathematical model of coupled cortical columns. *Biological Cybernetics*, *73*(4), 357–366. <https://doi.org/10.1007/bf00199471>
