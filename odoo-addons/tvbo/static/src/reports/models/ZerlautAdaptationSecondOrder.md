
**ZerlautAdaptationSecondOrder**

Second-order mean-field model of a conductance-based network of adaptive exponential integrate-and-fire (AdEx) excitatory and inhibitory neurons (di Volo et al. 2018, Zerlaut et al. 2018). It tracks the mean firing rates of the excitatory (E) and inhibitory (I) populations, their second-order statistics (the covariance matrix C_ee, C_ei, C_ii), the adaptation currents (W_e, W_i) and an Ornstein-Uhlenbeck noise drift (ou_drift). The population firing rate is given by a semi-analytic transfer function (TF) whose argument is the membrane-potential fluctuation regime (mu_V, sigma_V, T_V) and a phenomenological voltage threshold fitted by a second-order polynomial. The first and second derivatives of the transfer function with respect to the pre-synaptic rates are evaluated with the SAME central finite-difference stencil (df = 1e-7) used in the original TVB implementation, so the drift is reproduced bit-for-bit.

type: mean_field; system: continuous; autonomous: True; modes: 1; state variables: 8; parameters: 50; derived variables: 20; functions: 5.

**State Equations**

$$
\begin{aligned}
\dot{E} &= \frac{TFe - E + 0.5 C_{ee} d_{2 fefe e} + 0.5 C_{ei} d_{2 fefi e} + 0.5 C_{ei} d_{2 fife e} + 0.5 C_{ii} d_{2 fifi e}}{T} \\[0.6em]
\dot{I} &= \frac{TFi - I + 0.5 C_{ee} d_{2 fefe i} + 0.5 C_{ei} d_{2 fefi i} + 0.5 C_{ei} d_{2 fife i} + 0.5 C_{ii} d_{2 fifi i}}{T} \\[0.6em]
\dot{C}_{ee} &= \frac{\left(TFe - E\right)^{2} - 2 C_{ee} + 2 C_{ee} dfe_{TFe} + 2 C_{ei} dfi_{TFe} + \frac{TFe \left(\frac{1}{T} - TFe\right)}{N_{tot} \left(1 - g\right)}}{T} \\[0.6em]
\dot{C}_{ei} &= \frac{- 2 C_{ei} + C_{ee} dfe_{TFe} + C_{ei} dfe_{TFi} + C_{ei} dfi_{TFe} + C_{ii} dfi_{TFi} + \left(TFe - E\right) \left(TFi - I\right)}{T} \\[0.6em]
\dot{C}_{ii} &= \frac{\left(TFi - I\right)^{2} - 2 C_{ii} + 2 C_{ei} dfe_{TFi} + 2 C_{ii} dfi_{TFi} + \frac{TFi \left(\frac{1}{T} - TFi\right)}{N_{tot} g}}{T} \\[0.6em]
\dot{W}_{e} &= E b_{e} - \frac{W_{e}}{\tau_{w e}} + \frac{a_{e} \left(muV_{e} - E_{L e}\right)}{\tau_{w e}} \\[0.6em]
\dot{W}_{i} &= I b_{i} - \frac{W_{i}}{\tau_{w i}} + \frac{a_{i} \left(muV_{i} - E_{L i}\right)}{\tau_{w i}} \\[0.6em]
\dot{ou}_{drift} &= - \frac{ou_{drift}}{\tau_{OU}}
\end{aligned}
$$

where

$$
\begin{aligned}
E_{input excitatory} &= \begin{cases} 0 & \text{for}\: c_{glob} + external_{input ex ex} + E c_{local} + ou_{drift} weight_{noise} < 0 \\c_{glob} + external_{input ex ex} + E c_{local} + ou_{drift} weight_{noise} & \text{otherwise} \end{cases} \\
E_{input inhibitory} &= \begin{cases} 0 & \text{for}\: external_{input in ex} + E c_{local} + S_{i} c_{glob} + ou_{drift} weight_{noise} < 0 \\external_{input in ex} + E c_{local} + S_{i} c_{glob} + ou_{drift} weight_{noise} & \text{otherwise} \end{cases} \\
I_{input excitatory} &= external_{input ex in} + I c_{local} \\
I_{input inhibitory} &= external_{input in in} + I c_{local} \\
TFe &= \operatorname{TF}_{e}{\left(E,I,E_{input excitatory},I_{input excitatory},W_{e} \right)} \\
TFi &= \operatorname{TF}_{i}{\left(E,I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} \\
d_{2 fefi e} &= - 25000000 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} - 25000000 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 25000000 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 25000000 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} \\
d_{2 fefi i} &= - 25000000 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} - 25000000 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 25000000 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 25000000 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} \\
d_{2 fife e} &= - 25000000 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} - 25000000 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 25000000 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 25000000 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} \\
d_{2 fife i} &= - 25000000 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} - 25000000 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 25000000 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 25000000 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} \\
dfe_{TFe} &= - 5000 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 5000 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,I,E_{input excitatory},I_{input excitatory},W_{e} \right)} \\
dfe_{TFi} &= - 5000 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 5000 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} \\
dfi_{TFe} &= - 5000 \operatorname{TF}_{e}{\left(E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 5000 \operatorname{TF}_{e}{\left(E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} \\
dfi_{TFi} &= - 5000 \operatorname{TF}_{i}{\left(E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 5000 \operatorname{TF}_{i}{\left(E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} \\
muV_{e} &= \operatorname{muV}{\left(E,I,E_{input excitatory},I_{input excitatory},W_{e},E_{L e} \right)} \\
muV_{i} &= \operatorname{muV}{\left(E,I,E_{input inhibitory},I_{input inhibitory},W_{i},E_{L i} \right)} \\
d_{2 fefe e} &= 100000000.0 \operatorname{TF}_{e}{\left(1.0 \cdot 10^{-7} + E,I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 100000000.0 \operatorname{TF}_{e}{\left(-1.0 \cdot 10^{-7} + E,I,E_{input excitatory},I_{input excitatory},W_{e} \right)} - 200000000.0 TFe \\
d_{2 fefe i} &= 100000000.0 \operatorname{TF}_{i}{\left(1.0 \cdot 10^{-7} + E,I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 100000000.0 \operatorname{TF}_{i}{\left(-1.0 \cdot 10^{-7} + E,I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} - 200000000.0 TFi \\
d_{2 fifi e} &= 100000000.0 \operatorname{TF}_{e}{\left(E,1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} + 100000000.0 \operatorname{TF}_{e}{\left(E,-1.0 \cdot 10^{-7} + I,E_{input excitatory},I_{input excitatory},W_{e} \right)} - 200000000.0 TFe \\
d_{2 fifi i} &= 100000000.0 \operatorname{TF}_{i}{\left(E,1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} + 100000000.0 \operatorname{TF}_{i}{\left(E,-1.0 \cdot 10^{-7} + I,E_{input inhibitory},I_{input inhibitory},W_{i} \right)} - 200000000.0 TFi
\end{aligned}
$$

with

$$
\begin{aligned}
\operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)} &= \frac{- W + E_{leak} g_{L} + E_{e} Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + E_{i} Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}{g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)} \\[0.6em]
\operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)} &= \sqrt{\frac{Q_{e}^{2} \tau_{e}^{2} \left(E_{e} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right)}{\left(2 \tau_{e} + \frac{2 C_{m}}{g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}\right) \left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}} + \frac{Q_{i}^{2} \tau_{i}^{2} \left(E_{i} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}{\left(2 \tau_{i} + \frac{2 C_{m}}{g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}\right) \left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}}} \\[0.6em]
T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)} &= \frac{\frac{Q_{e}^{2} \tau_{e}^{2} \left(E_{e} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right)}{\left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}} + \frac{Q_{i}^{2} \tau_{i}^{2} \left(E_{i} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}{\left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}}}{\frac{Q_{e}^{2} \tau_{e}^{2} \left(E_{e} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right)}{\left(\tau_{e} + \frac{C_{m}}{g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}\right) \left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}} + \frac{Q_{i}^{2} \tau_{i}^{2} \left(E_{i} - \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{leak} \right)}\right)^{2} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}{\left(\tau_{i} + \frac{C_{m}}{g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)}\right) \left(g_{L} + Q_{e} \tau_{e} \left(K_{ext e} fe_{ext} + N_{tot} p_{connect e} \left(1 - g\right) \left(1.0 \cdot 10^{-6} + fe\right)\right) + Q_{i} \tau_{i} \left(K_{ext i} fi_{ext} + N_{tot} g p_{connect i} \left(1.0 \cdot 10^{-6} + fi\right)\right)\right)^{2}}} \\[0.6em]
\operatorname{TF}_{e}{\left(fe,fi,fe_{ext},fi_{ext},W \right)} &= \frac{0.5 \operatorname{erfc}{\left(\frac{0.707106781186547 \left(- \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)} + 1000 P_{e0} + 1000 P_{e1} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right) + 1000 P_{e2} \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right) + 1000 P_{e3} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}}{C_{m}}\right) + 1000 P_{e4} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right)^{2} + 1000 P_{e5} \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right)^{2} + 1000 P_{e6} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}}{C_{m}}\right)^{2} + 1000 P_{e7} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right) \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right) + 1000 P_{e8} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right) \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}}{C_{m}}\right) + 1000 P_{e9} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}}{C_{m}}\right) \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}\right)\right)}{\operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}} \right)}}{T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L e} \right)}} \\[0.6em]
\operatorname{TF}_{i}{\left(fe,fi,fe_{ext},fi_{ext},W \right)} &= \frac{0.5 \operatorname{erfc}{\left(\frac{0.707106781186547 \left(- \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)} + 1000 P_{i0} + 1000 P_{i1} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right) + 1000 P_{i2} \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right) + 1000 P_{i3} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}}{C_{m}}\right) + 1000 P_{i4} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right)^{2} + 1000 P_{i5} \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right)^{2} + 1000 P_{i6} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}}{C_{m}}\right)^{2} + 1000 P_{i7} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right) \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right) + 1000 P_{i8} \left(6 + 0.1 \operatorname{muV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right) \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}}{C_{m}}\right) + 1000 P_{i9} \left(-0.5 + \frac{g_{L} T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}}{C_{m}}\right) \left(-0.666666666666667 + 0.166666666666667 \operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}\right)\right)}{\operatorname{sigmaV}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}} \right)}}{T_{V}{\left(fe,fi,fe_{ext},fi_{ext},W,E_{L i} \right)}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:-------------------------------------------|:-----------------|:-------------------------------------------|
| $E$ | 0 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0.001, 0.25] axis=space | coupling, recorded | Firing rate of the excitatory population [kHz]. |
| $I$ | 0 | differential (order 1) | [0, inf]; enforce=clamp; Uniform [0.001, 0.25] axis=space |  | Firing rate of the inhibitory population [kHz]. |
| $C_{ee}$ | 0 | differential (order 1) | [0, 0.0005] |  | Variance of the excitatory population activity. |
| $C_{ei}$ | 0 | differential (order 1) | [-0.0005, 0.0005] |  | Covariance between the excitatory and inhibitory population activities. |
| $C_{ii}$ | 0 | differential (order 1) | [0, 0.0005] |  | Variance of the inhibitory population activity. |
| $W_{e}$ | 0 | differential (order 1) | [0, 200] |  | Adaptation current of the excitatory population [pA]. |
| $W_{i}$ | 0 | differential (order 1) | [0, 0] |  | Adaptation current of the inhibitory population [pA]. |
| $ou_{drift}$ | 0 | differential (order 1) | [0, 0] |  | Ornstein-Uhlenbeck noise drift. |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:------------------|--------:|:--------|:-----------------------|:-------------------------------------------|
| $g_{L}$ | 10 | $\mathrm{nS}$ | [0.1, 100], step=0.1 | leak conductance [nS] |
| $E_{L e}$ | -65 | $\mathrm{mV}$ | [-90, -60], step=0.1 | leak reversal potential for excitatory [mV] |
| $E_{L i}$ | -65 | $\mathrm{mV}$ | [-90, -60], step=0.1 | leak reversal potential for inhibitory [mV] |
| $C_{m}$ | 200 | $\mathrm{pF}$ | [10, 500], step=10 | membrane capacitance [pF] |
| $b_{e}$ | 60 | $\mathrm{pA}$ | [0, 150], step=1 | Excitatory adaptation current increment [pA] |
| $a_{e}$ | 4 | $\mathrm{nS}$ | [0, 20], step=0.1 | Excitatory adaptation conductance [nS] |
| $b_{i}$ | 0 | $\mathrm{pA}$ | [0, 100], step=0.1 | Inhibitory adaptation current increment [pA] |
| $a_{i}$ | 0 | $\mathrm{nS}$ | [0, 20], step=0.1 | Inhibitory adaptation conductance [nS] |
| $\tau_{w e}$ | 500 | $\mathrm{ms}$ | [1, 1000], step=1 | Adaptation time constant of excitatory neurons [ms] |
| $\tau_{w i}$ | 1 | $\mathrm{ms}$ | [1, 1000], step=1 | Adaptation time constant of inhibitory neurons [ms] |
| $E_{e}$ | 0 | $\mathrm{mV}$ | [-20, 20], step=0.01 | excitatory reversal potential [mV] |
| $E_{i}$ | -80 | $\mathrm{mV}$ | [-100, -60], step=1 | inhibitory reversal potential [mV] |
| $Q_{e}$ | 1.5 | $\mathrm{nS}$ | [0, 5], step=0.1 | excitatory quantal conductance [nS] |
| $Q_{i}$ | 5 | $\mathrm{nS}$ | [0, 10], step=0.1 | inhibitory quantal conductance [nS] |
| $\tau_{e}$ | 5 | $\mathrm{ms}$ | [1, 10], step=1 | excitatory decay [ms] |
| $\tau_{i}$ | 5 | $\mathrm{ms}$ | [0.5, 10], step=0.01 | inhibitory decay [ms] |
| $N_{tot}$ | 10000 |  | [1000, 50000], step=1000 | cell number |
| $p_{connect e}$ | 0.05 |  | [0.001, 0.2], step=0.001 | connectivity probability |
| $p_{connect i}$ | 0.05 |  | [0.001, 0.2], step=0.001 | connectivity probability |
| $g$ | 0.2 |  | [0.01, 0.4], step=0.01 | fraction of inhibitory cells |
| $K_{ext e}$ | 400 |  | [0, 10000], step=1 | Number of excitatory connexions from external population |
| $K_{ext i}$ | 0 |  | [0, 10000], step=1 | Number of inhibitory connexions from external population |
| $T$ | 20 | $\mathrm{ms}$ | [1, 20], step=0.1 | time scale of describing network activity |
| $P_{e0}$ | -0.0498 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 0) |
| $P_{e1}$ | 0.0051 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 1) |
| $P_{e2}$ | -0.0235 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 2) |
| $P_{e3}$ | 0.0023 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 3) |
| $P_{e4}$ | -0.0004 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 4) |
| $P_{e5}$ | 0.0105 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 5) |
| $P_{e6}$ | -0.0366 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 6) |
| $P_{e7}$ | 0.0074 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 7) |
| $P_{e8}$ | 0.0013 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 8) |
| $P_{e9}$ | -0.0407 |  | [-1, 1], step=1e-6 | Polynome of excitatory phenomenological threshold (coefficient 9) |
| $P_{i0}$ | -0.0515 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 0) |
| $P_{i1}$ | 0.004 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 1) |
| $P_{i2}$ | -0.0084 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 2) |
| $P_{i3}$ | 0.0002 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 3) |
| $P_{i4}$ | -0.0005 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 4) |
| $P_{i5}$ | 0.0014 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 5) |
| $P_{i6}$ | -0.0147 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 6) |
| $P_{i7}$ | 0.0045 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 7) |
| $P_{i8}$ | 0.0028 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 8) |
| $P_{i9}$ | -0.0154 |  | [-1, 1], step=1e-6 | Polynome of inhibitory phenomenological threshold (coefficient 9) |
| $external_{input ex ex}$ | 0 |  | [0, 0.1], step=0.001 | external drive |
| $external_{input ex in}$ | 0 |  | [0, 0.1], step=0.001 | external drive |
| $external_{input in ex}$ | 0 |  | [0, 0.1], step=0.001 | external drive |
| $external_{input in in}$ | 0 |  | [0, 0.1], step=0.001 | external drive |
| $\tau_{OU}$ | 5 | $\mathrm{ms}$ | [0.1, 10], step=0.01 | time constant noise |
| $weight_{noise}$ | 10.5 |  | [0, 50], step=1 | weight noise |
| $S_{i}$ | 1 |  | [0, 2], step=0.01 | Scaling of the remote input for the inhibitory population |

**Coupling Inputs**

c_glob, local_coupling

**References**

- Citation key 'DiVolo2018' not found.
- Zerlaut, Y., & Destexhe, A. (2018). A mean-field model of conductance-based networks of adaptive exponential integrate-and-fire neurons. *Neural Computation*.
