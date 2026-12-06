# MRAF assessment protocol

## Scientific questions and engineering interpretation

D1: Does the reference preserve the supplied geometry sufficiently to attribute changes to the intervention? D2: Is the absolute field accurate? D3: Are comparable changes correctly ordered? D4: Are response direction, magnitude and spatial distribution correct? D5: Does information loss create a spurious response under fixed mechanics? D6: Do original critical regions remain reliable?

The transferable logic is reference qualification, paired comparison, fixed identities, observation/physics separation, numerical resolution and disaggregated outcomes. The weld-specific operators, intervention tolerances and thresholds below are the original application contract. They are not universal engineering safety limits. MRAF diagnoses inadequacy; it does not correct a model.

## 3.1. Required inputs and assessment contract

Figure 1 outlines the assessment workflow. MRAF takes the supplied surface S, a reference geometry X⁰, a physically changed geometry X¹, observation operators O, corresponding FE fields y⁰ and y¹, and physical stress predictors gθ=100fθ, where fθ is the implemented dimensionless output. The common evaluation set Q contains the original material identities with positive areas aᵢ. Coordinates are in millimetres and stresses in MPa. Geometry/mesh/BVP bindings, numerical uncertainty screens and original High95/Q99 masks complete the input contract. Predictions and references are compared only after identity and coverage checks. The six dimensions are reported separately as measured quantities with pass, fail or not-testable status; no weighted aggregate relevance score is constructed.

The scalar reference is the clipped maximum principal tensile stress, averaged with original vertex-area weights over a 1 mm material neighborhood for primary T2. Secondary T2 uses current-coordinate 3D chord distance and the same areas. Both definitions are retained. The operator averages principal scalars, not tensors; the physical-change response uses each mesh’s own unperturbed reference.

sᵢ=max(λmax(σᵢ),0); yᵢ=Σⱼ∈Nᵢ aⱼsⱼ / Σⱼ∈Nᵢ aⱼ.

‖v‖a²=Σᵢ∈Q aᵢvᵢ²; Δy=y¹−y⁰; Δŷ=gθ(X¹)−gθ(X⁰).

## 3.2. Dimension-specific procedures and operational criteria

D1 — Geometric fidelity. Register original identities and weights, quantify the baseline reconstruction discrepancy, then verify that the changed field is confined to its prescribed support. For the tabulated regional reconstruction quantities, eᵢ is the vertical discrepancy between the reconstructed and supplied surfaces at common XY. Report its area-weighted RMS, maximum absolute value and weighted Q95/Q99. Separate these baseline quantities from intentional displacement. Admissibility additionally requires the archived topology, positive-Jacobian, mapping and within-source/site-pair footprint/RMS gates. No new universal geometric error tolerance is introduced; the numerical surface-preservation certificates define admissibility for each model.

RMSg=√(Σaᵢeᵢ²/Σaᵢ); dg,max=maxᵢ|eᵢ|.

D2 — Stress prediction accuracy. Score the absolute predicted field against the corresponding FE reference using normalized L2 and area-weighted MAE. In the model comparison, accuracy is constrained by the existing noninferiority rules relative to B0: whole-field L2, MAE and High95 MAE ratios cannot exceed 1.02. The FE reference’s separate 2% whole-field/3% regional mesh checks are not absolute neural-network accuracy thresholds. Thus an acceptable baseline comparison does not automatically qualify the predicted response.

Eσ=‖ŷ−y‖a/‖y‖a; MAEσ=Σaᵢ|ŷᵢ−yᵢ|/Σaᵢ.

D3 — Mechanical relevance ranking. Within each qualified source and intervention family, compare FE response norms under the prescribed area/displacement matching. The first C02 family uses Mᵣ=‖Δyᵣ‖a/‖yref‖a with a common fixed reference denominator. An FE pair is eligible only when its gap exceeds three times the summed numerical norm screens uᵣ and uₛ, normalized by that same denominator. The predicted order passes only if it matches the eligible FE order and its own gap exceeds three times the summed ML screens. Each ML screen is the maximum of the norm of the coarse–fine predicted response-field difference and paired software replay norm, using the same normalization. A mismatch or unresolved predicted gap cannot pass; these adverse outcomes remain in the eligible-pair accounting. An unresolved FE pair is not scored. No regional importance is assigned in advance.

Mᵣ=‖Δyᵣ‖a/‖yref‖a; |Mᵣ−Mₛ|>3(uᵣ+uₛ).

D4 — Quantitative mechanical adaptability. Evaluate the signed difference field using response L2 EΔ, relative magnitude error AΔ, weighted spatial correlation ρa and area-weighted sign agreement SΔ. The retained criteria are EΔ≤0.20, AΔ≤0.20, ρa≥0.80 and SΔ≥0.80. The sign mask R contains points satisfying the protocol’s FE numerical-resolution condition; empty or otherwise unresolved cases are not testable. Report response/error RMS in MPa beside relative errors. A norm match or correct ranking cannot replace any field criterion.

EΔ=‖Δŷ−Δy‖a/‖Δy‖a; AΔ=|‖Δŷ‖a/‖Δy‖a−1|.

ρa=Σaᵢ(Δŷᵢ−meanₐΔŷ)(Δyᵢ−meanₐΔy)/(‖Δŷ−meanₐΔŷ‖a‖Δy−meanₐΔy‖a).

In the correlation definition, μŷ and μy are original-area-weighted means of the two response fields. Sign agreement is the weighted fraction of eligible points having identical predicted and FE signs. The bounded pilot uses R={i:|Δyᵢ|>3uᵢ}, with uᵢ from the corresponding FE mesh/NULL/mapping screen. The earlier frozen diagnostic also retains its separately declared conservative software-qualified mask as a secondary result.

SΔ=Σᵢ∈R aᵢ I[sign(Δŷᵢ)=sign(Δyᵢ)]/Σᵢ∈R aᵢ.

D5 — Observation robustness. Keep FE geometry, loading, queries and targets fixed while applying the qualified observation operator O. Drift D is the norm of the changed prediction relative to the FULL prediction, divided by the unchanged reference norm. The operational limit is D≤0.02. When B0 drift is at least 0.02, a candidate also requires at least 50% reduction and an improvement exceeding three times the sum of the candidate and B0 paired software bounds. F111 is a privileged descriptor control, not a deployable reconstruction. Physically changed inputs and observation-only inputs are never merged into one robustness quantity.

D(O)=‖gθ(OX)−gθ(X)‖a/‖y⁰‖a.

D6 — Critical-region reliability. Evaluate response error on the fixed original High95 and Q99 material masks C, and evaluate absolute stress MAE, own95 IoU and original-Q99 missed area separately. The response limit is EΔ,C≤0.30 on numerically resolved critical fields. Noninferiority additionally limits High95 MAE to 1.02 times B0, High95 IoU decrease to 0.01 and Q99 missed-fraction increase to 0.01. H and Ĥ below use their respective area-weighted 95th-percentile thresholds on the same full query domain. Missing masks or unresolved fields remain not testable.

EΔ,C=‖(Δŷ−Δy)|C‖a/‖Δy|C‖a; IoU95=A(H∩Ĥ)/A(H∪Ĥ).

Critical response qualification also uses the archived empirical upper screen E⁺. Let uC be the FE numerical norm screen on C, ε the paired software replay bound in MPa and AC=Σᵢ∈C aᵢ. When ‖Δy|C‖a>uC, the upper screen below must not exceed 0.30; otherwise the bound is unavailable. These are operational numerical screens, not statistical confidence limits. The original-Q99 missed fraction is the area fraction of Q99 points predicted below the original FE 99th-percentile threshold q99.

E⁺Δ,C=(‖error|C‖a+uC+ε√AC)/(‖Δy|C‖a−uC).

Miss99=A({i∈Q99:ŷᵢ<q99})/A(Q99).

MRAF reports the six dimensions jointly without collapsing them into one score. The existing method-comparison rule requires all applicable response, observation and noninferiority guards, plus at least 20% response improvement over B0 beyond paired numerical screens. For whole-field qualification the empirical upper response error E⁺Δ,Q obtained from the upper-screen formula with C=Q must also be ≤0.20; point EΔ alone is descriptive. A not-testable mandatory endpoint prevents a complete qualification claim. Table 2 summarizes the six dimensions and their rules. Favorable aggregate error cannot compensate for a critical mechanical failure.

| Dimension | Required input and procedure | Operational interpretation |
|---|---|---|
| D1 Geometric fidelity | Original surface/IDs, areas, reconstructed FE trace, prescribed change; discrepancy and admissibility checks | Use existing geometry/Jacobian/mapping certificates and unrounded 2% within-pair matching; no new global RMS limit |
| D2 Stress accuracy | Absolute prediction/reference; Eσ, MAE and critical accuracy | Comparative noninferiority ratios ≤1.02; FE mesh criteria are separate |
| D3 Relevance ranking | Comparable FE/ML change norms; eligible FE gap >3 summed FE screens | Matching order with ML gap >3 summed ML screens; unresolved FE pairs unscored |
| D4 Adaptability | Signed change fields and resolved masks | EΔ≤0.20 and joint E⁺Δ,Q≤0.20; magnitude error≤0.20; correlation≥0.80; sign agreement≥0.80 |
| D5 Observation robustness | Qualified O; same geometry/BVP, targets and queries | Drift≤0.02; ≥50% reduction when B0 drift≥0.02, exceeding 3 software screens |
| D6 Critical reliability | Fixed original High95/Q99 plus predicted high sets | Critical response L2≤0.30; MAE ratio≤1.02; IoU/miss deterioration≤0.01 |

## Execution and reporting checklist

1. Freeze source groups, geometry selection, BVP, query identities, weights, masks and endpoint criteria before outcomes.
2. Bind each baseline/modified pair and every uncertainty screen to the exact saved reference; retain unresolved and failed cases.
3. Evaluate observation-only changes without changing FE targets; report native versus fixed context and identify privileged controls.
4. Report all six dimensions, physical MPa scales and denominators; no aggregate score or manually assigned regional importance.
5. Preserve every seed, context, mesh, T2 definition and critical-region result in machine-readable tables.
6. Interpret a joint pass only when every mandatory applicable guard passes. Numerical qualification is not experimental validation.
7. Use position and training-only template controls before attributing residual information specifically to measured geometry.
