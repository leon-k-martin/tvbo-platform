
**hhcell_1**

type: spiking; system: continuous; autonomous: True; modes: 1; state variables: 4; parameters: 26; derived variables: 6; events: 1.

**State Equations**

$$
\begin{aligned}
\dot{v} &= \frac{I_{syn} - g_{L} \left(v - E_{L}\right) - g_{K} n^{4} \left(v - E_{K}\right) - g_{Na} h m^{3} \left(v - E_{Na}\right)}{C} \\[0.6em]
\dot{m} &= \alpha_{m} \left(1 - m\right) - \beta_{m} m \\[0.6em]
\dot{h} &= \alpha_{h} \left(1 - h\right) - \beta_{h} h \\[0.6em]
\dot{n} &= \alpha_{n} \left(1 - n\right) - \beta_{n} n
\end{aligned}
$$

where

$$
\begin{aligned}
\alpha_{h} &= rate_{ah} e^{\frac{v - midpoint_{ah}}{scale_{ah}}} \\[0.6em]
\alpha_{m} &= \frac{rate_{am} \left(v - midpoint_{am}\right)}{scale_{am} \left(1 - e^{\frac{midpoint_{am} - v}{scale_{am}}}\right)} \\[0.6em]
\alpha_{n} &= \frac{rate_{an} \left(v - midpoint_{an}\right)}{scale_{an} \left(1 - e^{\frac{midpoint_{an} - v}{scale_{an}}}\right)} \\[0.6em]
\beta_{h} &= \frac{rate_{bh}}{1 + e^{\frac{midpoint_{bh} - v}{scale_{bh}}}} \\[0.6em]
\beta_{m} &= rate_{bm} e^{\frac{v - midpoint_{bm}}{scale_{bm}}} \\[0.6em]
\beta_{n} &= rate_{bn} e^{\frac{v - midpoint_{bn}}{scale_{bn}}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Unit | Equation | Flags |
|:--------|:------------|:--------|:---------------------|:-----------------|
| $v$ | -65 | $\mathrm{mV}$ | differential (order 1) | coupling, recorded |
| $m$ | 0.05 |  | differential (order 1) | recorded |
| $h$ | 0.6 |  | differential (order 1) | recorded |
| $n$ | 0.32 |  | differential (order 1) | recorded |

**Parameters**

| Parameter | Value | Unit |
|:---------|--------:|:--------|
| $C$ | 10 | $\mathrm{pF}$ |
| $g_{Na}$ | 1200 | $\mathrm{nS}$ |
| $g_{K}$ | 360 | $\mathrm{nS}$ |
| $g_{L}$ | 3 | $\mathrm{nS}$ |
| $E_{Na}$ | 50 | $\mathrm{mV}$ |
| $E_{K}$ | -77 | $\mathrm{mV}$ |
| $E_{L}$ | -54.3 | $\mathrm{mV}$ |
| $thresh$ | 20 | $\mathrm{mV}$ |
| $rate_{am}$ | 1 | $\mathrm{ms}^{-1}$ |
| $midpoint_{am}$ | -40 | $\mathrm{mV}$ |
| $scale_{am}$ | 10 | $\mathrm{mV}$ |
| $rate_{bm}$ | 4 | $\mathrm{ms}^{-1}$ |
| $midpoint_{bm}$ | -65 | $\mathrm{mV}$ |
| $scale_{bm}$ | -18 | $\mathrm{mV}$ |
| $rate_{ah}$ | 0.07 | $\mathrm{ms}^{-1}$ |
| $midpoint_{ah}$ | -65 | $\mathrm{mV}$ |
| $scale_{ah}$ | -20 | $\mathrm{mV}$ |
| $rate_{bh}$ | 1 | $\mathrm{ms}^{-1}$ |
| $midpoint_{bh}$ | -35 | $\mathrm{mV}$ |
| $scale_{bh}$ | 10 | $\mathrm{mV}$ |
| $rate_{an}$ | 0.1 | $\mathrm{ms}^{-1}$ |
| $midpoint_{an}$ | -55 | $\mathrm{mV}$ |
| $scale_{an}$ | 10 | $\mathrm{mV}$ |
| $rate_{bn}$ | 0.125 | $\mathrm{ms}^{-1}$ |
| $midpoint_{bn}$ | -65 | $\mathrm{mV}$ |
| $scale_{bn}$ | -80 | $\mathrm{mV}$ |

**Coupling Inputs**

I_syn

**Events**

- *spike*: when $v .gt. thresh$

