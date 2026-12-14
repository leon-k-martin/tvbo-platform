
**Epileptor3DStefanescuMcDonald**

Stefanescu-McDonald reduced 3D Epileptor variant migrated as a placeholder scaffold from the legacy tvb-o.owl ontology. The original publication for this exact variant could not be located; the only OWL-side parameter is `N` (population size, grounded to "regulation of resting membrane potential"). Equations are minimal placeholders: a fast (x1) - slow (z) excitable system inspired by the canonical Epileptor (Jirsa et al. 2014), gated by N. This scaffold preserves the ontology lineage and parameter grounding; it should be replaced with the published equations once located, or removed if the variant is confirmed obsolete.

type: neural_mass; system: continuous; autonomous: True; modes: 1; state variables: 2; parameters: 3.

**State Equations**

$$
\begin{aligned}
\dot{x}_{1} &= N \left(c_{glob} + x_{1} - z - \frac{x_{1}^{3}}{3}\right) \\[0.6em]
\dot{z} &= \frac{- z - 4 x_{0} + 4 x_{1}}{\tau_{z}}
\end{aligned}
$$

**State Variables**

| Variable | Initial value | Equation | Domain / sampling | Flags | Description |
|:--------|:------------|:---------------------|:----------------|:-----------------|:-------------------------------------------|
| $x_{1}$ | -1.5 | differential (order 1) | [-2, 2] | coupling, recorded | Fast excitable variable (placeholder Epileptor-like dynamics). |
| $z$ | 3 | differential (order 1) | [2, 5] |  | Slow permittivity / excitability variable. |

**Parameters**

| Parameter | Value | Unit | Domain / sampling | Description |
|:--------|--------:|:--------|:----------------------|:-------------------------------------------|
| $N$ | 1 |  | [0.1, 10], step=0.1 | Effective population size / scaling of the resting-state regulation term. |
| $x_{0}$ | -1.6 |  | [-2.4, -0.5], step=0.01 | Excitability parameter (Epileptor convention). |
| $\tau_{z}$ | 2857 | $\mathrm{ms}$ | [100, 10000], step=1 | Slow timescale for the z permittivity variable. |

**Coupling Inputs**

c_glob

