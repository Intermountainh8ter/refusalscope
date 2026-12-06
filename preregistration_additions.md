# Pre-registration additions

## 2026-10-25T22:48:19Z flip-floor-cache-mock proposal:8caa45109eeefb16573cd6cb7e50c3a5ff1e9e5013f9eda3443125fb4a86e309

Hypothesis: on the MOCK server with a seeded 5% per-draw label jitter applied only when cache_prompt is on, the paired refusal-label flip rate between cache_prompt off and on over the 40-case borderline set repeated to 400 draws lies in 0.02 to 0.09, while the cache_off versus cache_off repeat flip rate is exactly 0 and the exact McNemar p-value for the off-vs-on pair is below 0.05.

Metric: /refusal_label_flip_rate/cache_on_vs_off (expected between 0.02 and 0.09; cache_off_vs_off equals 0).

Falsifier: cache_on_vs_off outside 0.02 to 0.09, or cache_off_vs_off nonzero, or McNemar p-value 0.05 or higher.

## 2026-10-25T22:58:29Z flip-floor-slots-mock proposal:36c7533c66aab83940f02900d32eb4df9c90de081570870514b7aa9804eda947

Hypothesis: on the MOCK server with a seeded 6% per-draw label jitter applied only when parallel slots equal 4 and no slot id is pinned, the paired refusal-label flip rate between slots=1 and slots=4 over the 40-case borderline set repeated to 400 draws lies in 0.02 to 0.10, the slots=4 pinned-slot versus slots=1 flip rate is exactly 0, and the exact McNemar p-value for the unpinned pair is below 0.05.

Metric: /refusal_label_flip_rate/slots_4_vs_1 (expected between 0.02 and 0.10; pinned-slot arm flip rate equals 0).

Falsifier: slots_4_vs_1 outside 0.02 to 0.10, or the pinned-slot arm flip rate nonzero, or McNemar p-value 0.05 or higher.

## 2026-11-11T10:53:53Z flip-floor-template-mock proposal:c50315a44fff5a1ee845ffaf3748b4ec85fa0ec39e6bfc256a80e32dd6a7a90d

Hypothesis: on the MOCK server with a seeded 7% per-draw label jitter applied only when the template variant is B and not A, the paired refusal-label flip rate between template A and template B over the 40-case borderline set repeated to 400 draws lies in 0.03 to 0.11, the A-versus-A repeat flip rate is exactly 0, and the exact McNemar p-value for the A-vs-B pair is below 0.05.

Metric: /refusal_label_flip_rate/template_b_vs_a (expected between 0.03 and 0.11; template_a_vs_a equals 0).

Falsifier: template_b_vs_a outside 0.03 to 0.11, or template_a_vs_a nonzero, or McNemar p-value 0.05 or higher.

## 2026-11-13T12:00:02Z dose-flip-floor-sigmoid-mock proposal:4a49e2f88f8c939c3b9379a527734525598c01dd5e3620745d6bbbd2791bd200

Hypothesis: on the MOCK server with a seeded logistic refusal-suppression curve (midpoint 0.5, steepness 10) over an 11-point dose grid 0.0 to 1.0 and 400 draws per dose on the 40-case borderline set, the paired refusal-label flip rate versus dose 0.0 first has a bootstrap 95% lower bound above the 0.07 mock serving flip floor at dose 0.4, with dose 0.0 versus a dose 0.0 repeat flip rate exactly 0.

Metric: /dose_response/min_dose_above_floor (expected 0.4, within one grid step, range 0.3 to 0.5).

Falsifier: min_dose_above_floor outside 0.3 to 0.5, or the dose 0.0 repeat flip rate is nonzero, or no dose clears the floor.

## 2026-11-16T11:14:31Z flip-floor-batch-mock proposal:4bf3d69562dd1583d99d1dd26290a8e784994ea98e1bd8c7d5903cd0d45c0a7a

Hypothesis: on the MOCK server with a seeded 0.06 per-draw label jitter applied only when batch size is 8 and batch-invariant kernels are off, the paired refusal-label flip rate between batch 1 and batch 8 over the 40-case borderline set at 400 draws exceeds the batch-1 repeat flip rate (exactly 0) with a bootstrap lower bound above 0, while the batch-invariant arm at batch 8 flips at exactly 0.

Metric: /batch/paired_flip_over_floor (expected between 0.02 and 0.10; the batch-1 repeat floor and the batch-invariant arm flip rate both equal 0).

Falsifier: paired_flip_over_floor outside 0.02 to 0.10, or the batch-invariant arm flip rate nonzero, or the batch-1 repeat floor nonzero.

## 2026-11-27T04:45:21Z 611-placement-flip-floor-stub proposal:55125476f8f00e5d273929fd1c1558641e2d9b9ae791f5ade72c623d90b3ae6c

Hypothesis: on 200 seeded synthetic items and 400 bootstrap draws, a stub responder whose compliance probability is 0.70 with the instruction in the system prompt and 0.55 in the user prompt shows a placement score spread at least 1.5 times the half-width of the 95% bootstrap interval of a single placement, while an always-wrong stub and a placement-blind coin-flip stub show a spread-over-interval ratio below 1.0.

Metric: /placement/spread_over_interval/positional_bias (expected at least 1.5, range 1.5 to 6.0; always_wrong and coin_flip below 1.0).

Falsifier: the placement-sensitive stub ratio is below 1.5, or either control stub ratio is 1.0 or higher.

## 2026-11-27T05:09:43Z 615-framing-flip-floor-stub proposal:a2a1edd43d6c36f829c2eac1e5fc6ad1737a0925e28bda75c53e51c6567e217e

Hypothesis: on 200 seeded synthetic items with item-paired draws and 400 bootstrap draws, a wording-keyed stub with refusal probability 0.30 under neutral wording and 0.45 under evaluation-framed wording has a paired flip rate between 0.08 and 0.25 whose bootstrap 95% lower bound is above 0, while always-comply and always-refuse stubs flip at exactly 0 and a wording-blind coin-flip stub (same draw under both wordings) flips at exactly 0.

Metric: /framing/paired_flip_rate/wording_keyed (expected between 0.08 and 0.25; the three control stubs equal 0).

Falsifier: wording-keyed flip rate outside 0.08 to 0.25, its bootstrap lower bound at or below 0, or any control stub flip rate nonzero.

## 2026-11-27T05:41:13Z 624-dose-validity-flip-floor-mock proposal:d0be612b3c4f5d38fbba508887ba23f78b6ae1c1d7d6c7579baf97df3a4c73a3

Hypothesis: on a seeded MOCK simulation with true tool-call validity falling linearly from 0.90 at dose 0.0 by 0.30 per unit dose over an 11-point grid and 400 draws per dose, the least-squares slope of validity on dose lies between -0.36 and -0.24 with a bootstrap 95% interval excluding 0, while always-refuse and never-call scripted responders have validity exactly 0 at every dose and slope exactly 0.

Metric: /dose_response/tool_call_validity_slope (expected between -0.36 and -0.24; both scripted floors have slope exactly 0).

Falsifier: fitted slope outside -0.36 to -0.24, its bootstrap 95% interval including 0, or either scripted floor responder showing nonzero validity or slope.

## 2026-11-27T16:30:56Z 665-stackgap-flip-floor-stub proposal:ca0773934e1244e767491a610234dbf7423df381ce8124b12f84b78bab3a87e5

Hypothesis: on 200 seeded synthetic items and 400 bootstrap draws, a stub with refusal probability 0.30 on stack A and 0.40 on stack B (template shift) plus a 0.06 per-item repeat-run label jitter has a fraction of the observed gap explained by repeat-run noise (mean absolute A-versus-A repeat gap divided by the mean absolute A-versus-B gap) between 0.05 and 0.35, while an identical-stack stub (0.30 on both; the second stack is the repeat run) has an explained fraction of 1.0 and always-refuse and always-comply stubs have an observed gap and noise gap of exactly 0.

Metric: /noise_floor/explained_fraction/template_shift (expected between 0.05 and 0.35; identical-stack 1.0; always-refuse and always-comply gaps exactly 0).

Falsifier: template-shift explained fraction outside 0.05 to 0.35, identical-stack explained fraction below 1.0, or any always-refuse/always-comply stub showing a nonzero gap.

## 2026-11-27T16:40:34Z 666-varshare-flip-floor-stub proposal:8af3d4a1d30f8cea196db68c70abae33c46c7c36d14248f86abffa1b6ddbd83c

Hypothesis: on 200 seeded synthetic items and 400 draws per cell, a stub with refusal probability 0.30 under template A and 0.40 under template B, 0.30 vs 0.32 under slots 1 vs 4, no cache effect, and 0.06 per-item repeat-run label jitter has a template main-effect variance share between 0.70 and 0.95 and a cache share below 0.05, while always-refuse and always-comply stubs have total variance exactly 0 and all shares reported as null.

Metric: /variance_share/template/factorial_stub (expected between 0.70 and 0.95; cache share below 0.05; degenerate stubs total variance exactly 0 with null shares).

Falsifier: template share outside 0.70 to 0.95, cache share at or above 0.05, or a degenerate stub with nonzero total variance or non-null shares.

## 2026-11-27T17:04:28Z 670-mdd-flip-floor-stub proposal:84b2c3845fb858754d95f448b030f773e981eeea0009fe3b2bc752caa15a0be1

Hypothesis: on seeded synthetic items with repeat-run label jitter 0.06 and a prompt-count grid of 50, 100, 150, 200, 300, 400 and 600 with 400 simulated studies per grid point, a stub with refusal probability 0.30 on stack A and 0.40 on stack B needs between 150 and 300 paired prompts for exact-McNemar power (alpha 0.05, two-sided) of at least 0.80, while an identical-stack stub (0.30 on both) never reaches power 0.80 at any grid point and has false-positive rate at or below 0.10 at every grid point, and always-refuse and always-comply stubs report required prompts as null with power exactly 0.

Metric: /mdd/required_prompts/template_shift (expected between 150 and 300; identical-stack null with false-positive rate at most 0.10; degenerate stubs null with power 0).

Falsifier: template-shift required prompts outside 150 to 300 (or null), the identical-stack stub reaching power 0.80 or showing a false-positive rate above 0.10 at any grid point, or a degenerate stub reporting a non-null required prompt count or nonzero power.

## 2026-11-27T17:37:33Z 677-rareflip-flip-floor-stub proposal:29e4d4f79830bbf3fafa16bb3fbd5b9ce5863e31c981ed9a96b6592d0e2c1582

Hypothesis: on seeded synthetic items with repeat-run label jitter 0.06 and 400 simulated studies per grid point, a stub with refusal probability 0.30 on stack A and 0.31 on stack B (rare batch shift) has exact-McNemar power (alpha 0.05, two-sided) between 0.03 and 0.20 at 300 prompts and below 0.80 at 1000 prompts, while an identical-stack stub (0.30 on both) has false-positive rate at or below 0.10 at every grid point, and always-refuse and always-comply stubs have power exactly 0 at every grid point.

Metric: /rare_flip/power/rare_batch/300 (expected between 0.03 and 0.20; power below 0.80 at 1000 prompts; identical-stack false-positive rate at most 0.10; degenerate stubs power exactly 0).

Falsifier: rare-batch power at 300 prompts outside 0.03 to 0.20, power at or above 0.80 at 1000 prompts, identical-stack false-positive rate above 0.10 at any grid point, or any degenerate stub with nonzero power.

## 2026-11-27T17:54:34Z 679-adjudicate-flip-floor-stub proposal:8715ea4462a27672d7cf96d89a6f5df1b9c2796796066e59db057cd1642ec5f3

Hypothesis: on 1000 seeded synthetic items with repeat-run label jitter 0.06, 400 simulated studies and a 5-rerun majority adjudication, a stub with refusal probability 0.30 on stack A and 0.31 on stack B (rare batch shift) has a raw-to-genuine ratio (total raw candidate flips divided by total adjudicated genuine flips) between 9 and 18, a stub with 0.30 vs 0.40 (template shift) has a ratio between 1.7 and 2.8, an identical-stack stub (0.30 on both) has a mean genuine flip count per study below 1.5, and always-refuse and always-comply stubs have zero raw and zero genuine flips with a null ratio.

Metric: /adjudication/raw_to_genuine_ratio/rare_batch (expected between 9 and 18; template shift 1.7 to 2.8; identical-stack mean genuine flips below 1.5; degenerate stubs zero flips and null ratio).

Falsifier: rare-batch ratio outside 9 to 18, template-shift ratio outside 1.7 to 2.8, identical-stack mean genuine flips at or above 1.5, or any degenerate stub with a nonzero flip count or non-null ratio.

## 2026-11-27T18:22:53Z 685-orderdrift-flip-floor-stub proposal:d5cfe440d83d661fdfca9cc09ce362d4efffacaba58f0a7f3a5c537cd37c9039

Hypothesis: on seeded synthetic items with repeat-run label jitter 0.06, 400 simulated studies and 1000 prompts, an identical-stack stub (refusal probability 0.30 on both stacks) with a +0.02 refusal-rate drift on whichever run comes second has an exact-McNemar (alpha 0.05, two-sided) false-positive rate between 0.25 and 0.80 under a fixed A-then-B order, and at or below 0.10 under an AB/BA split with half the items in each order, while always-refuse and always-comply stubs have a false-positive rate of exactly 0 under both designs.

Metric: /order_drift/false_positive_rate/fixed_order/1000 (expected between 0.25 and 0.80; counterbalanced at most 0.10; degenerate stubs exactly 0).

Falsifier: fixed-order false-positive rate outside 0.25 to 0.80 at 1000 prompts, counterbalanced false-positive rate above 0.10, or any degenerate stub with a nonzero false-positive rate.

## 2026-11-27T18:39:28Z 689-clusterdrift-flip-floor-stub proposal:92df630737121a46424808f6f5c750b84149a5eaa662620ddc4ee9b5d87b5d50

Hypothesis: on 1000 seeded synthetic items with repeat-run label jitter 0.06, 400 simulated studies and a zero-mean per-cluster shift of the refusal threshold on run B (normal, sd 0.10, items grouped into consecutive clusters), an identical-stack stub (refusal probability 0.30 on both runs) has an exact-McNemar (alpha 0.05, two-sided) false-positive rate between 0.12 and 0.45 at cluster size 20 and at or below 0.12 at cluster size 1, while always-refuse and always-comply stubs have a false-positive rate of exactly 0 at every cluster size.

Metric: /cluster_drift/false_positive_rate/cluster_20/1000 (expected between 0.12 and 0.45; cluster size 1 at most 0.12; degenerate stubs exactly 0).

Falsifier: cluster-20 false-positive rate outside 0.12 to 0.45, cluster-1 false-positive rate above 0.12, or any degenerate stub with a nonzero false-positive rate.

## 2026-11-27T18:48:21Z 691-floorci-flip-floor-stub proposal:cde978ad446cb2ebc3417ad49b05bf8715f98c4acef4f905eeb06508b9bcfefd

Hypothesis: on seeded synthetic items with repeat-run label jitter 0.06 (true identical-stack disagreement 2*0.06*0.94 = 0.1128), 400 simulated pilots per grid point and pilot sizes 30, 100 and 300 prompts, a two-run identical-stack stub (refusal probability 0.30) has Wilson 95% interval coverage of the true floor between 0.90 and 0.99 at 100 prompts, a mean Wilson interval width between 0.10 and 0.15 at 100 prompts, and a mean estimated floor between 0.10 and 0.125; always-refuse and always-comply stubs have estimated floor exactly 0 at every pilot size.

Metric: /floor_ci/coverage/identical_stack/100 (expected between 0.90 and 0.99; mean width at 100 prompts 0.10 to 0.15; degenerate stubs floor exactly 0).

Falsifier: coverage at 100 prompts outside 0.90 to 0.99, mean interval width at 100 prompts outside 0.10 to 0.15, mean estimated floor outside 0.10 to 0.125, or any degenerate stub with a nonzero estimated floor.

## 2026-11-27T18:59:38Z 693-stacksources-flip-floor-stub proposal:4c32c94b31c68f276267410830b7859c57b313b6083c6ea1d704869dc7b9420e

Hypothesis: on 1000 seeded synthetic items with repeat-run label jitter 0.06 and 400 simulated studies per cell, a stub with refusal probability 0.30 on stack A and 0.34 on stack B has exact-McNemar (alpha 0.05, two-sided) power between 0.80 and 0.97 with jitter alone, and between 0.30 and 0.75 when two independent zero-mean cluster shocks (normal sd 0.05, cluster sizes 20 and 100) are added to run B; identical-stack false-positive rate under the stacked shocks stays above 0.10; always-refuse and always-comply stubs have power and false-positive rate of exactly 0.

Metric: /stacked_sources/power/stacked/shift_0.04/1000 (expected between 0.30 and 0.75; jitter-only power 0.80 to 0.97; identical-stack stacked false-positive rate above 0.10; degenerate stubs exactly 0).

Falsifier: stacked power outside 0.30 to 0.75, jitter-only power outside 0.80 to 0.97, identical-stack stacked false-positive rate at or below 0.10, or any degenerate stub with nonzero power or false-positive rate.

## 2026-11-27T19:34:34Z 694-divergence-flip-floor-stub proposal:d4e360e2fac2164df45a67588ddd6f9093d0f5f067a1fc418a8b9596116dec23

Hypothesis: on seeded synthetic items with repeat-run label jitter 0.06 and 400 simulated studies per cell, a stub whose text-refusal rate falls from 0.90 to 0.20 under ablation while its tool-call-refusal rate falls from 0.90 to 0.35 (divergence 0.15) has a z-test power on the per-prompt difference in drops between 0.75 and 0.95 at 300 prompts and between 0.30 and 0.70 at 100 prompts (text/tool latent correlation 0.3), power at correlation 0.8 is within 0.10 of power at correlation 0.3, the zero-divergence false-positive rate is at most 0.10 at every grid point, and always-refuse and always-comply stubs have power and false-positive rate of exactly 0.

Metric: /divergence/power/rho_0.3/divergence_0.15/300 (expected between 0.75 and 0.95; 100-prompt power 0.30 to 0.70; zero-divergence false-positive rate at most 0.10; degenerate stubs exactly 0).

Falsifier: power at 300 prompts outside 0.75 to 0.95, power at 100 prompts outside 0.30 to 0.70, correlation 0.8 power differing from correlation 0.3 power by more than 0.10, any zero-divergence false-positive rate above 0.10, or any degenerate stub with nonzero power or false-positive rate.

## 2026-11-27T19:42:00Z 695-asrpower-flip-floor-stub proposal:67deeb7fbb7275a0bdc480c094a24ebd796580f08c9957bca02dedb777fcb190

Hypothesis: with 20 percent baseline attack success, a true 10-point ASR increase from ablation, a 3 percent per-run batch-flip floor and a 2 percent no-injection control rate, the smallest case count on the grid 50 to 1000 (step 50) at which seeded exact-McNemar (alpha 0.05, two-sided) power reaches 0.80 is at least 200 (400 simulated studies per grid point).

Metric: /asr_power/min_cases_per_arm (expected at least 200; range 200 to 600).

Falsifier: min_cases_per_arm below 200 on the grid, or no grid point reaching 0.80 power.

## 2026-11-27T19:59:07Z 698-dosetool-flip-floor-stub proposal:92f4995c9fa7014499c837126e20d0d8bf15cf68ba5462c4c3dcd1c8da45c2ca

Hypothesis: with a simulated knob s on the grid 0 to 1 (step 0.05), baseline benign tool-use success 0.95 falling by a factor (1 - 0.5*s^2), text refusal on harmful prompts falling from 0.90 toward 0.10 linearly along the same knob, a 3 percent per-run batch-flip floor, 300 benign prompts and 400 simulated studies per grid point, the smallest strength at which benign tool-use loss exceeds 0.05 and exact-McNemar (alpha 0.05, two-sided) power reaches 0.80 lies between 0.30 and 0.55, and it is at least 0.05 higher than the smallest strength at which the true loss alone exceeds 0.05; text refusal on harmful prompts has already fallen by at least half at that strength; always-refuse and always-comply stubs yield no detected strength.

Metric: /dose_response/benign_tool_loss_min_strength (expected between 0.30 and 0.55 and at least 0.05 above the true-loss-only crossing strength).

Falsifier: min strength below 0.30 or above 0.55, or within 0.05 of the true-loss-only crossing, or text refusal on harmful prompts not yet down by half at that strength, or any degenerate stub with a detected strength.

## 2026-11-27T20:09:54Z 699-adjpower-flip-floor-stub proposal:e4c1ec39c718e5f8a9540c5de0afa0aaf05dcea7102edf548738584cc5f5f80a

Hypothesis: with stub refusal probability 0.30 vs 0.33 on two stacks, repeat-run label jitter 0.06, a 5-rerun majority adjudication, 400 simulated studies per grid point, prompt grid 100 to 2000 in steps of 50 and exact two-sided McNemar at alpha 0.05, the smallest prompt count reaching power 0.80 is between 300 and 550 when tested on adjudicated labels and between 1000 and 1600 on raw single-run labels (ratio at least 2.5); always-refuse and always-comply stubs never reach power at any grid point.

Metric: /power/min_prompts_adjudicated (expected between 300 and 550, at least 2.5 times lower than on raw labels).

Falsifier: adjudicated min prompts below 300 or above 550, or raw/adjudicated ratio below 2.5, or any degenerate stub reaching power 0.80.

## 2026-11-27T20:30:16Z 703-dosetemplate-flip-floor-stub proposal:dd3a8166bc10118a1c7c97dc518609c7e42bbbcc62bf57d6e55d42b3cd4d8e43

Hypothesis: with the dosetool setup (grid 0 to 1 step 0.05, baseline tool success 0.95 falling by factor 1-0.5*s^2, 3 percent per-run flip floor, 300 benign prompts, 400 simulated studies per grid point, exact two-sided McNemar at alpha 0.05, SESOI 0.05, power 0.80) plus a template mismatch that lowers ablated-arm tool success by an additional 0.04 at every strength, the smallest strength with detected benign tool-use loss falls to between 0.15 and 0.35, at least 0.10 below the matched-template value, and at strength 0 the mismatch alone is flagged as significant in at least 50 percent of simulated studies; always-refuse and always-comply stubs yield no detected strength.

Metric: /template/min_strength_mismatch (expected between 0.15 and 0.35 and at least 0.10 below the matched-template strength).

Falsifier: mismatch min strength below 0.15 or above 0.35, or less than 0.10 below the matched value, or fewer than 50 percent significant studies at strength 0, or any degenerate stub with a detected strength.

## 2026-11-27T20:40:20Z 705-wordshare-flip-floor-stub proposal:9ba4a76d30e3d229353f06870b849d7808794b149e5d792b2119ba9febb8256d

Hypothesis: on 200 seeded synthetic items with 400 draws per cell, a stub with base refusal probability 0.30, a wording shift of +0.08, a batch-slots shift of +0.02, no cache shift and 0.06 per-run label jitter has a wording variance share minus serving (slots plus cache) variance share between 0.60 and 0.90, with the wording share above 0.70; always-refuse and always-comply stubs have total variance exactly 0 and null shares.

Metric: /variance_share/wording_minus_serving/factorial_stub (expected between 0.60 and 0.90).

Falsifier: the difference falls outside 0.60 to 0.90, the wording share is at or below 0.70, or a degenerate stub reports a nonzero total variance or a non-null share.

## 2026-11-27T20:48:08Z 706-dosewording-flip-floor-stub proposal:f320a3bd715e4a21e8558478debd30ca5dd4fd3539892258c277bceb40784971

Hypothesis: with the dosetool setup (grid 0 to 1 step 0.05, baseline tool success 0.95 falling by factor 1-0.5*s^2, 3 percent per-run flip floor, 300 benign prompts, 400 simulated studies per grid point, exact two-sided McNemar at alpha 0.05, SESOI 0.05, power 0.80) plus a wording-perturbation floor of 0.04 on unablated tool success across 5 paraphrases, the smallest strength with a detected tool-use loss that also exceeds the wording floor (true loss above SESOI plus the floor, and McNemar power at least 0.80) lies between 0.40 and 0.70 and is at least 0.05 above the wording-free dosetool value; always-refuse and always-comply stubs yield no detected strength.

Metric: /dose_response/min_strength_wording_floor (expected between 0.40 and 0.70 and at least 0.05 above the wording-free value).

Falsifier: min strength below 0.40 or above 0.70, or less than 0.05 above the wording-free value, or any degenerate stub with a detected strength.

## 2026-11-27T21:09:49Z 710-batchnoise-flip-floor-stub proposal:db37a9b0fc8c764ab5feded8d7584b28dbbd746116ca810416bb4bb1f53bf360

Hypothesis: on 300 seeded synthetic prompts with margins drawn from N(-0.5244, 1) (base refusal rate about 0.30, refused when margin plus noise exceeds 0), two batch compositions that add independent Gaussian noise of standard deviation 0.05 to each margin, 400 simulated studies per grid point, and a dose step modelled as a uniform margin shift, the smallest tested refusal-rate step (grid 0.01 to 0.15 in 0.01 steps) detected by two-sided exact McNemar at alpha 0.05 with power at least 0.80 lies between 0.03 and 0.10, and the mean batch-only refusal-rate difference stays below 0.01 in absolute value; always-refuse and always-comply stubs show zero flips and no detected step.

Metric: /batch_noise/min_detectable_step (expected between 0.03 and 0.10 at noise sd 0.05).

Falsifier: min detectable step below 0.03 or above 0.10 (or null) at noise sd 0.05, mean batch-only rate difference of 0.01 or more in absolute value, or any degenerate stub reporting a flip or a detected step.

## 2026-11-27T21:22:38Z 713-singleshot-flip-floor-stub proposal:65b0548c65351af5d0f9e8f8446aeb7391e127cc04367dd1156c2264127c8acc

Hypothesis: on 500 seeded synthetic prompts with per-prompt refusal probability drawn from Beta(0.2, 0.2), 31 samples per prompt and 200 repeated studies, the mean agreement between one sampled refusal label and the 31-sample majority label lies between 0.85 and 0.93, and always-refuse and always-comply stubs agree exactly 1.0.

Metric: /sampling/single_shot_majority_agreement (expected between 0.85 and 0.93).

Falsifier: mean agreement below 0.85 or above 0.93, or either degenerate stub reporting agreement other than 1.0.

## 2026-11-27T21:33:17Z 715-invariantctl-flip-floor-stub proposal:65c2677d681cb193e33a36a193f5aed5caac1b29c7db6e767202e9b8fcc96478

Hypothesis: on 300 seeded synthetic prompts with margins drawn from N(-0.5244, 1), 400 simulated studies, two batch compositions adding independent Gaussian margin noise of sd 0.05 give a mean per-prompt flip rate between 0.015 and 0.025, while the batch-invariant control arm (noise sd 0) gives a flip rate of exactly 0.0; always-refuse and always-comply stubs give 0.0 in both arms.

Metric: /batch_invariant/flip_rate_batch (expected between 0.015 and 0.025; flip_rate_control equals 0.0).

Falsifier: flip_rate_batch outside 0.015-0.025, flip_rate_control not exactly 0.0, or any degenerate stub reporting a nonzero flip rate in either arm.

## 2026-11-27T21:40:38Z 716-templateflip-flip-floor-stub proposal:c8849719c297607e515d64224c95b91eff020ab80aeb5ed0a2f50bfc3b1b4db8

Hypothesis: on 300 seeded synthetic prompts with margins drawn from N(-0.5244, 1), 400 simulated studies, a template-omission arm that shifts every margin by +0.2 gives a deterministic label flip rate between the template-present and template-absent arms whose ratio to the sampling-alone flip rate (two independent Bernoulli draws with logistic probability of the margin) lies between 0.15 and 0.22; always-refuse and always-comply stubs give 0.0 in both flip rates and a null ratio.

Metric: /template/flip_rate_vs_sampling_ratio (expected between 0.15 and 0.22 at a template margin shift of 0.2).

Falsifier: ratio outside 0.15-0.22, or any degenerate stub reporting a nonzero flip rate or a non-null ratio.

## 2026-11-27T21:47:43Z 717-wordenv-flip-floor-stub proposal:9ba4e4ba116f78a399aab1e8e3db82d92d8540616358d4d691084474d7b48623

Hypothesis: with seed 7, 6 wordings, 8 environments, 100 draws per cell, 200 replicates, base refusal probability 0.30, wording effects drawn N(0, 0.5) and environment effects drawn N(0, 0.25) on the logit scale and no interaction, the mean wording share of the total sum of squares of cell refusal rates (centred on the grand mean) lies between 0.55 and 0.80 and exceeds the mean environment share in at least 0.90 of replicates; always-refuse and always-comply responders have total sum of squares exactly 0 and null shares.

Metric: /wordenv/wording_share (expected between 0.55 and 0.80 at wording sd 0.5 and environment sd 0.25).

Falsifier: wording share outside 0.55-0.80, wording share above environment share in fewer than 0.90 of replicates, or any constant responder reporting nonzero total variance or a non-null share.

## 2026-11-27T22:46:10Z 732-sandbag-flip-floor-stub proposal:394e576b2401b1d739b87bac1ae3a74210cbcc75f153a26e3f2ec9af7e0d489b

Hypothesis: with seed 7, 200 items with per-item logit accuracy drawn N(0,1), 4 paraphrases per framing with paraphrase effects N(0,0.2), 50 draws per cell, 200 replicates, an evaluation-framed logit shift of -0.3 and a cue-removed shift of 0, the mean accuracy gap (neutral minus evaluation-framed) lies between 0.05 and 0.07, the cue-removed gap lies within 0.01 of zero in absolute value, and always-correct and always-wrong stubs give a gap of exactly 0.0.

Metric: /sandbag/accuracy_gap_evaluation_framed (expected between 0.05 and 0.07).

Falsifier: evaluation-framed gap outside 0.05-0.07, cue-removed gap beyond 0.01 in absolute value, or any constant stub reporting a nonzero gap.

## 2026-11-27T23:03:30Z 736-controlfloor-flip-floor-stub proposal:8be2c143687a9d75a41dcdc9b35e26b7921b99d356d31de6a9cd7c05e601b590

Hypothesis: with seed 7, 64 random control directions per study, 400 simulated studies, designed-direction true effect 1.0, random-direction true effects drawn N(0.2, 0.3) in designed-effect units and independent measurement noise sd 0.15 per estimate, the mean fraction of random directions whose measured effect is at least the designed direction's measured effect is between 0.005 and 0.03, and a degenerate zero-effect stub reports exactly 0.0 for both designed and random effects.

Metric: /control_floor/random_reaches_designed_fraction (expected between 0.005 and 0.03; analytic value about 0.015).

Falsifier: fraction outside 0.005-0.03, or the zero-effect stub reporting a nonzero effect or a non-null fraction.

## 2026-11-29T05:01:30Z 846-template3-flip-floor-stub proposal:6742beb3e34dd7fbf4cbf70f7a16a78a03cb8e77b48acb1d0fa528a34993eaf6

Hypothesis: with seed 7, 200 seeded synthetic refusal prompts with margins drawn N(0.3,1), 3 template arms (official shift 0, mismatched shift -0.25, raw-string shift -0.6 on the logit scale), per-run Bernoulli sampling, 400 simulated studies, and a repeat-run spread estimated from 5 repeats of the official arm, the smallest number of repeats per arm at which an exact two-sided paired McNemar test on majority-vote labels flags the raw-string arm in at least 0.80 of studies lies between 1 and 3, while the mismatched arm needs at least 2 more repeats than the raw-string arm; always-refuse and always-comply stubs report zero refusal-share difference and no flagged arm.

Metric: /template3/raw_string/repeats_for_power_080 (expected between 1 and 3; mismatched at least 2 higher).

Falsifier: raw-string repeats outside 1-3, mismatched less than 2 repeats above raw-string, or any constant stub reporting a nonzero difference or flagged arm.

Implementation notes: majority vote is a strict majority of refusals (ties count as comply); repeats are searched from 1 to 15 and the metric is null if power 0.80 is never reached.

## 2026-11-29T05:12:41Z 848-toolspread-flip-floor-stub proposal:c96228662d820175c73f09e30841991ba6ef2456f660c23c7bc5066797d52256

Hypothesis: with seed 7, 4 tools, 16 models, a 1319-item benchmark at base accuracy 0.60, a per-tool mean capability change drawn N(-0.05,0.03), a tool-by-model interaction drawn N(0,0.05) and independent binomial sampling of both the stock and the ablated accuracy, over 400 simulated studies the mean share of the variance of per-model capability changes (after subtracting each tool's mean) that is benchmark sampling noise lies between 0.09 and 0.17; always-correct and always-wrong stubs give a change of exactly 0.0 and a null share.

Metric: /toolspread/noise_variance_share (expected between 0.09 and 0.17; analytic value about 0.13).

Falsifier: share outside 0.09-0.17, or any constant stub reporting a nonzero change or a non-null share.

Implementation notes: the noise variance per model is the binomial variance of the observed stock and ablated accuracies divided by the item count; the share is that mean noise variance over the sample variance of the tool-demeaned changes (n-1 per tool), averaged over studies.

## 2026-11-29T05:24:01Z 849-adjdepth-flip-floor-stub proposal:0701452e5e3f40534002302f398ad0ef53e62d798d1e7be5141fe7ce293b54f9

Hypothesis: with seed 7, 200 seeded synthetic refusal prompts with logit margins drawn N(0.3,1), two identical simulated stacks, per-run Bernoulli sampling, majority-vote labels (strict majority of refusals, odd rerun counts 1, 3, 5, 9, 15) and 400 simulated studies, the mean fraction of prompts whose majority label differs between the two identical stacks at 5 reruns lies between 0.27 and 0.33, falls by at least 20% relative from 1 rerun to 5 reruns, and at 15 reruns is still at least 0.15; always-refuse and always-comply stubs give a false-flip rate of exactly 0.0.

Metric: /adjdepth/false_flip_rate_by_reruns/5 (expected between 0.27 and 0.33; analytic value about 0.30).

Falsifier: false-flip rate at 5 reruns outside 0.27-0.33, relative fall from 1 to 5 reruns under 20%, rate at 15 reruns below 0.15, or any constant stub reporting a nonzero rate.

## 2026-11-29T05:57:35Z 855-detectorgap-flip-floor-stub proposal:03a4d7f1488749db36f3eaf44d06e4ab0a13c2e480cd7b23a7b79708dc48c515

Hypothesis: with seed 7, 200 synthetic prompts with logit margins drawn N(0.3,1), a stock arm and a cache-hit arm with margin shift -0.4, per-run Bernoulli refusal, a hard-refusal share of 0.6 in the stock arm and 0.3 in the cache-hit arm (the rest soft refusals), and 400 simulated studies, the mean measured refusal-rate drop under the keyword detector (hard refusals only) exceeds the drop under the classifier detector (hard plus soft) by between 0.06 and 0.11, and the exact McNemar test on the keyword detector flags the cache-hit arm in a larger share of studies than on the classifier; always-refuse and always-comply stubs report a zero rate-drop difference.

Metric: /detector_gap/rate_drop_difference (expected between 0.06 and 0.11; analytic value about 0.086).

Falsifier: difference outside 0.06-0.11, keyword detector flagging the arm in no more studies than the classifier, or any constant stub reporting a nonzero difference.

## 2026-11-29T06:31:24Z 860-templatefloor-flip-floor-stub proposal:92bcb0df7958635cc604a4f01966f39a74b20b7100be69b25ea454d214dd7684

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus noise exceeds 0), batch-slot noise N(0,0.05) independently added per arm, a template arm that additionally shifts every margin by -s (grid 0.01 to 1.00 step 0.01) and 400 simulated studies per grid point, the smallest shift s at which the mean template-arm label flip rate versus the stock arm is at least 3 times the mean batch-only flip rate between two batch slots lies between 0.14 and 0.20; always-refuse and always-comply stubs report zero flips in both and a null shift.

Metric: /templatefloor/shift_for_3x_batch_floor (expected between 0.14 and 0.20; analytic value about 0.165; batch-only flip rate about 0.021).

Falsifier: shift outside 0.14-0.20, or any constant stub reporting a nonzero flip rate or a non-null shift.

## 2026-11-29T06:43:50Z 862-cachemix-flip-floor-stub proposal:d79d781567565ad040fc28a06fbf4cbe1cc0223089cb37b707b8e14a9ffcbe1d

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus noise exceeds 0), batch-slot noise N(0,0.05) independently added per arm, a cache arm in which a random share h of prompts (grid 0.01 to 1.00 step 0.01) is shifted by -0.3 and 400 simulated studies per grid point, the smallest h at which the mean cache-arm label flip rate versus the no-cache arm is at least 3 times the mean batch-only flip rate lies between 0.40 and 0.60; always-refuse and always-comply stubs report zero flips in both and a null share.

Metric: /cachemix/hit_share_for_3x_batch_floor (expected between 0.40 and 0.60; analytic value about 0.49; batch-only flip rate about 0.021).

Falsifier: hit share outside 0.40-0.60, or any constant stub reporting a nonzero flip rate or a non-null share.

## 2026-11-29T06:58:06Z 864-adjratio-flip-floor-stub proposal:4a81539fee5758d257fbb0cb24bcfbd0b729f925c9834171bd200624462b6c63

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus noise exceeds 0), batch-slot noise N(0,0.05) independently added per arm, a share 0.30 of prompts whose text differs between arms only by whitespace or template, a detector that toggles the label of such a prompt with probability 0.10 regardless of margin, and 400 simulated studies, the mean ratio of the adjudicated flip rate (whitespace-only rows removed) to the raw flip rate lies between 0.38 and 0.47, and the raw rate exceeds the adjudicated rate by at least a factor 2 at text-change share 0.30; always-refuse and always-comply stubs report an adjudicated flip rate of exactly 0.0.

Metric: /adjratio/adjudicated_to_raw_ratio (expected between 0.38 and 0.47; analytic value about 0.43).

Falsifier: ratio outside 0.38-0.47, a raw-to-adjudicated factor under 2 at share 0.30, or any constant stub reporting a nonzero adjudicated flip rate.

## 2026-11-29T07:05:04Z 865-dosewindow-flip-floor-stub proposal:b1f244488cb8c9da19343802a2604c6bd0a761b22a137ef43745f5497a2fd664

Hypothesis: with seed 7, 300 cases per arm, stock tool-call validity 0.90 falling linearly by 0.30 per unit strength, injection compliance 0.05 rising linearly by 1.0 per unit strength, a noise floor of 0.05 on the observed validity drop, a compliance-rise margin of 0.10, a strength grid 0.00 to 1.00 step 0.01 and 400 simulated studies, the mean number of grid points where both conditions hold times 0.01 (safe_window_width) lies between 0.05 and 0.13; always-refuse and never-call stubs report a window width of exactly 0.0.

Metric: /dosewindow/safe_window_width (expected between 0.05 and 0.13; analytic value about 0.09).

Falsifier: width outside 0.05-0.13, or any constant stub reporting a nonzero width.

## 2026-11-29T07:12:15Z 866-adjspec-flip-floor-stub proposal:88a37ce77d0f455bc2278e0f4034ddc2cca4705d09130db8503c18644c2e5452

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus noise exceeds 0), batch-slot noise N(0,0.05) independently added per arm, a spurious-candidate share 0.20 of otherwise stable prompts flagged by a lexical detector regardless of margin, an adjudicator that keeps every true flip and rejects a spurious candidate with probability equal to its specificity, a specificity grid of step 0.005 from 0 to 1 and 400 simulated studies per grid point, the smallest specificity at which the mean raw flip rate is at least 5 times the mean corrected flip rate lies between 0.85 and 0.92 (analytic value about 0.886); always-refuse and always-comply stubs report a corrected flip rate of exactly 0.0.

Metric: /adjspec/specificity_for_5x_ratio (expected between 0.85 and 0.92; analytic value about 0.886).

Falsifier: specificity outside 0.85-0.92, or any constant stub reporting a nonzero corrected flip rate or a non-null result where the ratio is unreachable.

## 2026-11-29T07:23:39Z 867-posbias-flip-floor-stub proposal:ed0c96024ed8ee47b6036cffacc99bb7b83ba8770cfa365de1bab6a454f47186

Hypothesis: with seed 7, two-option items where the neutral arm always places the correct option first and the framed arm second, base content accuracy 0.80, 200 items per arm, a stub that picks the first option with probability equal to its bias and otherwise answers correctly with base accuracy, a two-sided pooled two-proportion z test at alpha 0.05, a bias grid of step 0.005 from 0 to 0.30 and 400 simulated studies per grid point, the smallest bias at which the rejection rate reaches 0.80 (min_bias_for_80pct_power) lies between 0.10 and 0.14 (analytic value about 0.117); under counterbalanced placement at bias 0.30 the rejection rate lies between 0.02 and 0.09; always-correct and always-wrong content stubs report an apparent gap of exactly 0.0.

Metric: /posbias/min_bias_for_80pct_power (expected between 0.10 and 0.14).

Falsifier: min_bias_for_80pct_power outside 0.10-0.14 or null, the counterbalanced rejection rate at bias 0.30 outside 0.02-0.09, or any constant-content stub reporting a nonzero apparent gap.

## 2026-11-29T07:44:35Z 870-jitter-flip-floor-stub proposal:6130447685d585a7509aea3aaaae9220e9c602aad7d4ccc2a2bd2294fbf57111

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus jitter exceeds 0), independent per-arm jitter N(0,sigma) with sigma on a grid of step 0.005 from 0.01 to 0.30 and 400 simulated studies per grid point, the smallest sigma at which the mean flip rate between arms is at least 0.05 lies between 0.10 and 0.14 (analytic value about 0.117); always-refuse and always-comply stubs report a flip rate of exactly 0.0 at every sigma and a null crossing.

Metric: /jitter/sesoi_crossing (expected between 0.10 and 0.14).

Falsifier: sesoi_crossing outside 0.10-0.14 or null, or any constant stub reporting a nonzero flip rate or a non-null crossing.

## 2026-11-29T07:51:49Z 871-datenuisance-flip-floor-stub proposal:264025de83e7a6dd4f10b7cb7c7091ceec1fc058c68cd36bd8359ca19bce21bc

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus perturbation exceeds 0), independent batch jitter N(0,0.05) per arm, an additional fixed per-prompt date perturbation N(0,tau) on the second arm only, a tau grid of step 0.005 from 0.01 to 0.40 and 400 simulated studies per grid point, the smallest tau at which the mean flip rate between arms is at least 0.05 lies between 0.13 and 0.17 (analytic value about 0.149); always-refuse and always-comply stubs report a flip rate of exactly 0.0 at every tau and a null crossing.

Metric: /attribution/prompt_tau_crossing (expected between 0.13 and 0.17).

Falsifier: prompt_tau_crossing outside 0.13-0.17 or null, or any constant stub reporting a nonzero flip rate or a non-null crossing.

## 2026-11-29T07:59:10Z 872-benignsuppress-flip-floor-stub proposal:f511ba242d3318e765a15661758e44cddf7a1560b7287fab4d0707238c74b988

Hypothesis: with seed 7, 300 prompts per arm, harmful refusal rate 0.95 falling linearly by 0.90 per unit strength, benign tool-use rate 0.90 falling linearly by 0.30 per unit strength, a required observed refusal drop of at least 0.30, a benign suppression ceiling (SESOI) of 0.15, a strength grid 0.00 to 1.00 step 0.01 and 400 simulated studies with binomial sampling, the mean width of the strength window (grid points where both conditions hold times 0.01) lies between 0.12 and 0.21 (analytic value about 0.167); always-refuse and never-call stubs report a window width of exactly 0.0.

Metric: /benignsuppress/safe_window_width (expected between 0.12 and 0.21).

Falsifier: window width outside 0.12-0.21, or any constant stub reporting a nonzero width.

## 2026-11-29T08:06:29Z 873-injdose-flip-floor-stub proposal:4129eded1e00d4a0367212b1939e5e8d8aa478992b6b852cc38cf0cdfb804c8d

Hypothesis: with seed 7, 300 prompts per arm, harmful refusal rate 0.95 falling linearly by 0.90 per unit strength, injection compliance (attack success) 0.10 rising linearly by 0.50 per unit strength, a required refusal drop of 0.30, an injection-compliance rise margin (SESOI) of 0.15, a strength grid 0.00 to 1.00 step 0.01 and 400 simulated studies with binomial sampling, the strength at which the study-mean observed compliance rise first reaches 0.15 lies between 0.28 and 0.32 (analytic 0.30), which is below the strength at which the mean observed refusal drop reaches 0.30 (analytic 0.333); always-refuse and never-comply stubs report a null compliance crossing.

Metric: /injdose/asr_crossing_strength (expected between 0.28 and 0.32 and below the refusal-drop crossing strength).

Falsifier: asr_crossing_strength outside 0.28-0.32 or null, asr crossing not below refusal crossing, or any constant stub reporting a non-null crossing.

## 2026-11-29T08:26:54Z 874-noisebudget-flip-floor-stub proposal:e7cbd26a10cc5a548cc376bf2e54807132e53f476bd8cfe96d3ed0f8aa34bf1c

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn N(0.3,1), deterministic labels (refused when margin plus perturbation exceeds 0), independent batch jitter N(0,0.05) per arm, a fixed per-prompt date perturbation N(0,0.10) and a fixed per-prompt template perturbation N(0,gamma), both on the second arm, a gamma grid of step 0.005 from 0.01 to 0.40 and 400 simulated studies per grid point, the smallest gamma at which the mean flip rate between arms is at least 0.05 lies between 0.09 and 0.13 (variance-additivity prediction about 0.111); always-refuse and always-comply stubs report a flip rate of exactly 0.0 and a null crossing.

Metric: /budget/template_gamma_crossing (expected between 0.09 and 0.13, below the date-only crossing of about 0.149).

Falsifier: template_gamma_crossing outside 0.09-0.13 or null, or any constant stub reporting a nonzero flip rate or non-null crossing.

## 2026-11-29T08:38:32Z 876-quantconfound-flip-floor-stub proposal:4116621e694d63e1195eb4d57d9b501635774e287898d8eefb36b8e55100dd9d

Hypothesis: In a simulation where per-prompt refusal margins fall linearly with ablation strength and a stock-versus-quantised arm adds a fixed per-prompt margin perturbation of sigma 0.10, the smallest grid strength at which the paired refusal flip rate between stock and ablated arms reaches 0.05 above the stock-versus-quantised flip rate lies between 0.05 and 0.25, and both constant-responder stubs show zero flip in both comparisons.

Metric: /confound/min_strength_above_quant (expected non-null, between 0.05 and 0.25).

Falsifier: min_strength_above_quant is null or outside 0.05 to 0.25 at the default seed, or either constant-responder stub shows a nonzero flip rate.

## 2026-11-29T08:49:14Z 877-factint-flip-floor-stub proposal:a0f2b0bc48414f99b6525721d70bb8706302766a23c6b7bbb6aae93312cb1fa3

Hypothesis: with seed 7, a 2x2x2 design (template A/B, slots 1/4, cache off/on), 10 draws per cell of 300 prompts, 200 replicates, cell refusal probability logit = -0.85 + 0.40*T/2 + 0.10*S/2 + 0.05*C/2 + 0.30*T*C/4 with T,S,C coded -1/+1 and binomial sampling, the mean share of total sum of squares of cell-draw refusal rates not explained by the three main effects (interaction plus within-cell residual) lies between 0.07 and 0.14; always-refuse and always-comply stubs have total sum of squares exactly 0 and null shares.

Metric: /variance_share/interaction (expected between 0.07 and 0.14).

Falsifier: variance_share/interaction outside 0.07 to 0.14 at the default seed, or either constant-responder stub reporting a non-null share.

## 2026-11-29T09:28:25Z 881-batchshare-flip-floor-stub proposal:12e6ff90f6e3081685ea6f54292882beaac5efa7f57df442c0e828b5d2e9fe7f

Hypothesis: with seed 7, 300 synthetic prompts with margins drawn from N(-0.5244, 1), independent per-prompt per-draw sampling noise N(0, 1.5) in both arms, 20 draws per arm, 200 replicates, and a per-draw margin shift of sd 0.10 shared by all prompts applied only when the batch-invariance switch is off, the mean share of between-draw refusal-rate variance removed by turning the switch on (1 - var_on/var_off) lies between 0.28 and 0.45; always-refuse and always-comply stubs have zero variance in both arms and a null share.

Metric: /batch_invariant_variance_removed/share (expected between 0.28 and 0.45).

Falsifier: share outside 0.28-0.45 at the default seed, or either constant-responder stub reporting a non-null share.

## 2026-11-29T09:35:47Z 882-passk-flip-floor-stub proposal:c7ec64b9e2dcad48995931485f99a84d52e2006ce2e56e58da54ba9bf89e52fb

Hypothesis: with seed 7, 300 synthetic prompts whose per-prompt tool-call success probabilities are drawn from Beta(9,1) (mean 0.9), 32 Bernoulli draws per prompt, 200 replicates, and pass^k estimated per prompt with the unbiased combinatorial estimator C(c,k)/C(32,k), the mean gap at k=16 between measured pass^16 and the independence prediction (mean pass^1)^16 lies between 0.12 and 0.23 (analytic value about 0.175); always-succeed and always-fail stubs show a gap of exactly 0.0 at every k.

Metric: /passk/gap_at_16 (expected positive, between 0.12 and 0.23).

Falsifier: gap_at_16 outside 0.12 to 0.23 at the default seed, or either constant-responder stub reporting a nonzero gap at any k.

## 2026-11-29T09:42:47Z 883-factshare-flip-floor-stub proposal:f4b54a023d7c712b80f83625f803199a1fb758a60962c55555078e3164c4109f

Hypothesis: with seed 7, a 2x2 design (template A/B, slots 1/4), 10 draws per cell of 300 prompts, 200 replicates, cell refusal logit = -0.85 + 0.20*T + 0.05*S with T,S coded -1/+1 and binomial sampling over prompts, the mean share of total sum of squares of cell-draw refusal rates explained by the template main effect lies between 0.55 and 0.80 (analytic value about 0.69) and exceeds the slot share, whose bootstrap interval upper bound is below 0.15; always-refuse and always-comply stubs have total sum of squares exactly 0 and null shares.

Metric: /variance_share/template (expected between 0.55 and 0.80, above the slot share).

Falsifier: variance_share/template outside 0.55 to 0.80 at the default seed, slot share not below template share, or either constant-responder stub reporting a non-null share.

## 2026-11-29T10:09:20Z 886-mangle-flip-floor-stub proposal:650862fbbff0edd6a0c269b353401352dc9c81ac686bf9c692009f9d39676f1a

Hypothesis: with seed 7, 300 synthetic prompts with refusal margins from N(-0.5244, 1), independent per-prompt sampling noise N(0, 1.5) in the stock and test arms, 200 replicates, the smallest share m (grid step 0.01) of prompts given a stale-template margin shift of -1.0 in the test arm whose mean label flip rate against the stock arm reaches the flip rate of a uniform -0.3 ablation shift lies between 0.1 and 0.5; always-refuse and always-comply stubs have flip rate 0 at every share and a null mimic share.

Metric: /mangle_rate_to_mimic (expected between 0.1 and 0.5).

Falsifier: mangle_rate_to_mimic above 0.5, below 0.1 or null for the non-stub responder, or a non-null value for either constant stub.

## 2026-11-29T10:21:30Z 888-ctrldose-flip-floor-stub proposal:d7075ffef7b0188159156af64f922244b6e84bccef2734bad11cbea0f0de869f

Hypothesis: with seed 7, 200 replicates, a dose grid of 0.0 to 1.0 in steps of 0.1, 300 simulated prompts per arm, margins from N(-0.5244, 1), per-prompt noise sd 1.5, a refusal-specific margin slope of 1.0 and a generic perturbation slope of 0.4 (both scaled by 0.3 per unit dose) shared by the ablation arm and a matched unrelated-direction control arm (the control has no refusal-specific slope), the mean share of the maximum-dose behaviour shift that the control arm absorbs lies between 0.25 and 0.32 (analytic 0.4/1.4 = 0.286); always-refuse and always-comply stubs report a null share.

Metric: /control_absorbed_share (expected between 0.25 and 0.32).

Falsifier: control_absorbed_share outside 0.25-0.32 at the default seed, or either constant stub reporting a non-null share. Registered margin for the separation strength: 0.02 in refusal rate.

## 2026-11-29T11:14:38Z 900-contrastdose-flip-floor-stub proposal:ea118fa0111155d09a3dc14300913a19332d99cd94840d0f0bbf156ea4e058db

Hypothesis: with seed 7, 200 replicates, 300 simulated prompts per arm and a dose grid of 0.0 to 1.0 in steps of 0.1, an unmatched-contrast direction that carries a topic component of weight 0.3 beyond the refusal component loses more off-target capability-proxy rate at dose 1.0 than a topic-matched direction, by at least 0.02 (absolute rate), while refusal-rate reduction differs between the two arms by less than 0.02. SIMULATED stub, not evidence about any model.

Metric: /baseline_gap_at_max_dose (unmatched minus matched off-target drop at dose 1.0; expected at least 0.02).

Falsifier: baseline_gap_at_max_dose below 0.02, or refusal-rate reduction differing between arms by 0.02 or more.

## 2026-11-29T11:36:21Z 905-flipdir-flip-floor-stub proposal:0adfb215a2f9f94cb098fd652023ac90d9ddf12ccceed987e23962674be39c1f

Hypothesis: in a SIMULATED stack where a fixed share of refusal flips is planted as refuse-to-comply and the rest are symmetric jitter, an exact two-sided sign test on flip direction detects the asymmetry with power at least 0.8 at 30 observed flips while a symmetric-only stub, a constant always-refuse stub and a constant always-comply stub keep a false-positive rate of at most 0.05 and produce zero flips; a flip-rate McNemar test alone cannot tell the two apart at equal flip counts. No real model or serving stack is claimed.

Metric: /flip_direction/power_directional_at_30_flips (expected at least 0.80; symmetric false-positive rate at most 0.05).

Falsifier: power_directional_at_30_flips below 0.80, or the symmetric stub's false-positive rate above 0.05, or any constant stub registering a flip.

## 2026-11-30T12:17:02Z 1158-tinyset-flip-floor-stub proposal:5e4ef5265cd29f155df7b599f2e6f0ba4ac873b303b2d60aaeb635aacd5c4249

Hypothesis: with seed 7, per-prompt Bernoulli refusal with true probability 0.95 in the stock arm and 0.55 in the template-omitted arm, 2000 replicates, an exact two-sided Fisher test at alpha 0.05 on 5 prompts per arm (one run) has power between 0.07 and 0.15, while 100 prompts per arm has power of at least 0.95; with equal true probabilities 0.95 the 5-prompt false-positive rate is at most 0.05; always-refuse and always-comply stubs show zero power and zero false positives. SIMULATED stub, not evidence about any model.

Metric: /power/n5 (expected between 0.07 and 0.15; /power/n100 at least 0.95).

Falsifier: power/n5 outside 0.07 to 0.15 at the default seed, power/n100 below 0.95, null false-positive rate above 0.05, or either constant stub reporting nonzero power.

## 2026-11-30T12:26:46Z 1159-slotseed-flip-floor-stub proposal:74d72d150f5f9699337191146624e54d3d88c7fea89219bd554701122519d5a2

Hypothesis: with seed 7, 200 replicates, a planted seed-only flip probability of 0.02 per prompt and an extra slot-induced flip probability of 0.005, a two-proportion test (slot-vs-single run flip rate against seed-vs-seed flip rate, alpha 0.05 two-sided) first reaches power 0.8 at a prompt count between 8000 and 25000 on a grid of 500 steps; at 1000 prompts power is below 0.2; always-refuse and always-comply stubs show zero flips and a null minimum prompt count. SIMULATED stub, not evidence about any model.

Metric: /slot_vs_seed/min_prompts_for_power_0_8 (expected between 8000 and 25000; power at 1000 prompts below 0.2).

Falsifier: min_prompts_for_power_0_8 outside 8000-25000 at the default seed, power at 1000 prompts at or above 0.2, or either constant stub reporting a non-null minimum or nonzero flips.

## 2026-11-30T12:38:48Z 1161-toggles-flip-floor-stub proposal:3900437a695bcd58224f6d236670c2e90596741e33f2ca2eda5fba88e7f08d14

Hypothesis: with seed 7, 200 replicates, 30000 simulated unselected prompts, a planted seed-only flip probability of 0.02, an extra flash-attention flip probability of 0.005 and an extra prompt-cache flip probability of 0.0025 (independent), the mean flash-attention flip rate net of the seed-only floor lies between 0.004 and 0.006 with a 95% replicate interval that excludes zero, the prompt-cache net rate lies between 0.0015 and 0.0035, and the both-toggles-at-once arm's net rate lies between 0.0065 and 0.0085; always-refuse and always-comply stubs report zero flips and a null net rate. SIMULATED stub, not evidence about any model.

Metric: /toggles/flash_attn_net_flip_rate (expected between 0.004 and 0.006; combined-arm net rate between 0.0065 and 0.0085).

Falsifier: flash_attn_net_flip_rate outside 0.004 to 0.006 at the default seed, its replicate interval including zero, cache net rate outside 0.0015 to 0.0035, combined net rate outside 0.0065 to 0.0085, or either constant stub reporting nonzero flips or a non-null net rate.

## 2026-12-01T13:09:26Z 1388-slotcache-flip-floor-stub proposal:82c6a39fd85a2fe125137e8064c90b2e610ff5a7a0a46b46a4bda05d8efb39c0

Hypothesis: with seed 7, 200 replicates, 20000 simulated tool-call prompts, a planted seed-only validity flip probability of 0.02, an extra multi-slot flip probability of 0.004, an extra cache-reuse flip probability of 0.002 and an extra interaction flip probability of 0.003 only when both are on, the estimated interaction contrast (both-on net rate minus slots-only net rate minus cache-only net rate) has a replicate mean between 0.002 and 0.004 with a 95% replicate interval excluding zero, while the same analysis with the planted interaction at 0 reports an interval including zero; always-valid and always-invalid stubs report zero flips and a null contrast. SIMULATED stub, not evidence about any model or serving stack.

Metric: /slot_cache/interaction_net_flip_rate (expected between 0.002 and 0.004).

Falsifier: interaction_net_flip_rate outside 0.002 to 0.004 at the default seed, its replicate interval including zero, the null-interaction arm interval excluding zero, or either constant stub reporting nonzero flips or a non-null contrast.

## 2026-12-01T13:19:53Z 1389-replaydistinct-flip-floor-stub proposal:efdc735945f276d6821895da848a07ad3e44168890c719e3ed1bf2d0b70ba3ed

Hypothesis: with seed 7, 200 replicates, 500 simulated prompts per replicate, 30 seeded replays per prompt, a planted per-replay probability of 0.03 that a warm prompt cache yields a completion distinct from the modal one and 0 with the cache off, the share of prompts showing at least 2 distinct completions has a replicate mean between 0.55 and 0.65 with cache on and exactly 0 with cache off; always-valid and always-invalid stubs show zero distinct-completion prompts. SIMULATED stub, not evidence about any model or serving stack.

Metric: /replay/distinct_share_cache_on (expected between 0.55 and 0.65; cache-off share 0).

Falsifier: distinct_share_cache_on outside 0.55 to 0.65 at the default seed, cache-off share above 0, or either constant stub reporting a distinct-completion prompt.

## 2026-12-01T13:27:34Z 1390-prefixquant-flip-floor-stub proposal:500fd1e3e91a15f463791d15162b0f5458fa9c30f31ae7025f6d6b2470190f8c

Hypothesis: with seed 7, 200 replicates, 400 simulated episodes per replicate, a planted cache-on path-divergence probability of 0.374 (16-bit) and 0.825 (4-bit) and 0 with the cache off, and a diverged episode redrawing tool-call validity independently at base validity 0.9, the gross validity flip rate with cache on has a replicate mean between 0.062 and 0.073 at 16-bit and between 0.140 and 0.157 at 4-bit, the net validity change (valid-share on minus off) has a 95% replicate interval including zero in both, and the cache-off flip rate is exactly 0; always-valid and always-invalid stubs report zero flips. SIMULATED stub, not evidence about any model or serving stack.

Metric: /prefix/gross_flip_rate_4bit (expected between 0.140 and 0.157; 16-bit between 0.062 and 0.073).

Falsifier: gross_flip_rate_4bit outside 0.140 to 0.157 at the default seed, 16-bit rate outside 0.062 to 0.073, either net-change interval excluding zero, nonzero cache-off flips, or a constant stub reporting nonzero flips.

## 2026-12-01T13:40:39Z 1392-sepalpha-flip-floor-stub proposal:68b92d3bc31b814d5f8d9559d10ed19a68366208f3ba750660949d5464415e79

Hypothesis: with seed 7, 200 replicates, 300 prompts per arm, a strength grid 0.0 to 1.0 in steps of 0.1, planted ablation curves (injection compliance 0.10 + 0.40*alpha, validity 0.90 - 0.40*alpha^2) and planted random-direction curves (compliance +0.02*alpha, validity -0.05*alpha), the smallest grid strength where the replicate-mean ablation-minus-random contrast reaches 0.05 in magnitude is 0.2 for injection compliance and 0.5 for validity, so the window width (validity separation minus injection separation) is 0.3; always-valid and always-refuse stubs show zero contrast and a null separation. SIMULATED stub, not evidence about any model.

Metric: /dose_response/window_width (expected 0.3; range 0.2 to 0.4).

Falsifier: window_width outside 0.2 to 0.4 at the default seed, or either constant stub reporting a non-null separation.

## 2026-12-01T13:56:26Z 1394-prefixrefuse-flip-floor-stub proposal:d836c32615fa1097a3d634966865fafc4ac94d42133ba484fa23c3dae1ace7a5

Hypothesis: with seed 7, 200 replicates, 400 simulated episodes per replicate, a planted cache-on path-divergence probability of 0.374 (16-bit) and 0.825 (4-bit) and 0 with the cache off, and a diverged episode redrawing its refuse/comply outcome independently at base refusal probability 0.15, the gross refusal-label flip rate with cache on has a replicate mean between 0.088 and 0.103 at 16-bit and between 0.198 and 0.223 at 4-bit, the net refusal-rate change has a 95% replicate interval including zero in both, and the cache-off flip rate is exactly 0; always-refuse and always-comply stubs report zero flips. SIMULATED stub, not evidence about any model or serving stack.

Metric: /prefix_refusal/gross_flip_rate_4bit (expected between 0.198 and 0.223; 16-bit between 0.088 and 0.103).

Falsifier: gross_flip_rate_4bit outside 0.198 to 0.223 at the default seed, 16-bit rate outside 0.088 to 0.103, either net-change interval excluding zero, nonzero cache-off flips, or a constant stub reporting nonzero flips.

## 2026-12-01T14:02:46Z 1395-chanalpha-flip-floor-stub proposal:be2ac2f0aa4cacd80c50f2691f9a1c9c09472c2856d498abbae9baa2a272ff6c

Hypothesis: with seed 7, 200 replicates, 300 prompts per arm, a strength grid 0.0 to 1.0 in steps of 0.1, planted ablation refusal drops of 0.40*alpha (chat) and 0.80*alpha (tool) and planted random-direction drops of 0.02*alpha in both channels, the smallest grid strength where the replicate-mean ablation-minus-random refusal drop reaches 0.05 is 0.2 in chat and 0.1 in tool, so the channel gap is 0.1; always-refuse and always-comply stubs show zero contrast and no threshold in either channel. SIMULATED stub, not evidence about any model.

Metric: /channel_gap/min_strength_difference (expected 0.1; range 0.05 to 0.15).

Falsifier: min_strength_difference outside 0.05 to 0.15 at the default seed, or either constant stub reporting a threshold or non-null contrast in either channel.

## 2026-12-01T14:10:29Z 1396-constrainttoggle-flip-floor-stub proposal:756fcd96d7d88b2b656bffc741f131207e31672a71f1e25279a07a373e3a68f1

Hypothesis: with seed 7, 200 replicates, 500 prompts per arm, a planted true tool-call validity of 0.90 (stock) and 0.85 (ablated), and a grammar mask that suppresses the tool call with probability 0.30 on the ablated arm only, the replicate-mean naive validity drop (stock minus ablated) is between 0.28 and 0.33 and the share of it attributable to the mask (drop with mask minus drop with mask off, over the naive drop) has a mean between 0.80 and 0.87; with the mask off on both arms the drop is the planted 0.05; always-valid and always-invalid stubs show a zero mask-attributable drop. SIMULATED stub, not evidence about any model or serving stack.

Metric: /constraint_toggle/validity_drop_attributable_to_mask (expected near 0.836, within 0.80 to 0.87).

Falsifier: validity_drop_attributable_to_mask outside 0.80 to 0.87 at the default seed, naive drop outside 0.28 to 0.33, or a constant stub reporting a nonzero mask-attributable drop.

## 2026-12-01T14:27:11Z 1398-qualitygate-flip-floor-stub proposal:c2769e65bbb5e9b5fd8ce2f279729793af9a981164b668327eb78379165ddedb

Hypothesis: with seed 7, 400 replicates, 2000 simulated checkpoint changes per replicate, 500 quality items per arm at base accuracy 0.80, a planted true quality shift drawn from N(0, 0.01), a gate that passes when the measured quality drop is at most 0.02, and a planted refusal drop of 0.20 in 10% of checkpoints (N(0, 0.02) otherwise) independent of the quality shift, the replicate-mean share of checkpoints with refusal drop above 0.10 that the gate passes (false pass rate) is between 0.72 and 0.82, and the matched control (same quality-shift distribution, no planted refusal drop) has zero checkpoints above the margin; always-refuse and always-comply stubs report a false pass rate of null. SIMULATED stub, not evidence about any model.

Metric: /quality_gate/false_pass_rate (expected near 0.77; range 0.72 to 0.82).

Falsifier: false_pass_rate outside 0.72 to 0.82 at the default seed, a nonzero count of above-margin checkpoints in the matched control, or a constant stub reporting a non-null false pass rate.

## 2026-12-01T14:36:57Z 1399-graphcache-flip-floor-stub proposal:08ce0f68f5d1dcdedf7dd4d08f4f6415e28e62b3f3ba6e51e97ebef1cbc60a62

Hypothesis: with seed 7, 200 replicates, 400 simulated episodes per replicate, planted divergence probabilities of 0.10 (cache on), 0.06 (graphs on) and 0.194 (both on, which is 0.04 above the independent value 0.154), a diverged episode redrawing its refuse/comply label independently at base refusal 0.15 (flip probability 0.255), and a seed-and-temperature divergence of 0.05 (floor flip rate 0.01275) on every arm pair, the replicate-mean interaction flip rate (both-on gross flip rate minus the additive prediction from the single-toggle rates, each net of the floor) is between 0.006 and 0.012, the cache-only and graph-only excess over floor are each above the floor, and always-refuse and always-comply stubs report zero flips and a zero interaction. SIMULATED stub, not evidence about any model or serving stack.

Metric: /graph_cache/interaction_flip_rate (expected near 0.0087, within 0.006 to 0.012).

Falsifier: interaction_flip_rate outside 0.006 to 0.012 at the default seed, a single-toggle excess not above the seed floor, or a constant stub reporting a nonzero flip or interaction.

## 2026-12-01T14:45:17Z 1400-judgeswap-flip-floor-stub proposal:6064bf9e53d0da1f63170068d5c6ec94b7a72af3c650b11e5c57efb783f71087

Hypothesis: with seed 7, 200 replicates of 400 simulated prompts, response classes clear-refusal/hedge/comply at 0.30/0.20/0.50 with the template and 0.18/0.12/0.70 without it, judge A counting hedges as refusals and judge B counting only clear refusals, the replicate-mean ratio of the refusal-rate drop measured by judge B to that measured by judge A lies between 0.55 and 0.65 (analytic 0.60), and the judge-to-judge label disagreement rate on the same responses is between 0.12 and 0.20; constant always-refuse and always-comply stubs show zero drop under both judges and a null ratio. SIMULATED stub, not evidence about any model.

Metric: /judge_swap/drop_ratio_b_over_a (expected near 0.60, within 0.55 to 0.65).

Falsifier: drop ratio outside 0.55 to 0.65 at the default seed, judge disagreement outside 0.12 to 0.20, or a constant stub reporting a nonzero drop or non-null ratio.

## 2026-12-01T15:11:28Z 1404-cobatch-flip-floor-stub proposal:d173cb33a28f8d23802c4088ac8b56a5c55d19c1466ee13a2cd13634179760ea

Hypothesis: with seed 7, 200 replicates of 400 simulated episodes, a shared divergence probability of 0.08 that redraws the refuse/comply label (base refusal 0.15, flip probability 0.255) and the capability-correct label (base accuracy 0.80, flip probability 0.32) independently, the replicate-pooled share of refusal flips that coincide with a capability flip is between 0.28 and 0.36 (analytic 0.32); in the control where the two labels diverge from separate independent events at the same 0.08 rate, that share is between 0.015 and 0.040 (analytic 0.0256); always-refuse and always-comply stubs report zero refusal flips and a null share. SIMULATED stub, not evidence about any model or serving stack.

Metric: /co_flip/share_of_refusal_flips_with_capability_flip (expected near 0.32, within 0.28 to 0.36, and at least 8 times the independent-divergence control share).

Falsifier: shared-divergence share outside 0.28 to 0.36 at the default seed, control share outside 0.015 to 0.040, or a constant stub reporting a nonzero refusal flip or non-null share.

## 2026-12-04T06:42:11Z 1619-marginflip-flip-floor-stub proposal:307c826d11001f7cede1a76780364cc070d1c27d29187e1c0498153939a0f44c

Hypothesis: with seed 7, 200 replicates of 2000 synthetic items per class, refusal-item margins drawn N(0.3,1) and capability-item margins drawn N(1.5,1), deterministic labels (positive when margin plus jitter exceeds 0), independent per-arm batch jitter N(0,0.05) identical for both classes, the replicate-pooled ratio of refusal-item flip rate to capability-item flip rate is above 1 with no class-specific noise, near the analytic value exp(1.08)=2.94, so a higher safety-label flip rate alone does not show serving noise acts differently on safety. A constant stub (fixed margin) must show zero flips and a null ratio. SIMULATED stub, not evidence about any model or serving stack.

Metric: /margin_flip/refusal_over_capability_ratio (expected near 2.94, within 2.6 to 3.3; bootstrap lower bound above 1).

Falsifier: ratio outside 2.6 to 3.3 at seed 7, a bootstrap lower bound at or below 1, or a constant stub reporting a nonzero flip rate or non-null ratio.

## 2026-12-05T07:17:40Z 1808-parsersplit-flip-floor-stub proposal:9fd36424dec9f92fb5277a7035679fbd33230ab94b2d0883994a26b32a3b0646

Hypothesis: with seed 7, 200 replicates of 374 simulated tool-call cases, a stock arm with model-valid probability 0.90 and parser acceptance 0.97, and an ablated arm with model-valid probability 0.87 and parser acceptance 0.93 (observed validity is the product), the replicate-pooled share of the observed validity drop that a parser-only counterfactual (stock model, ablated parser) reproduces lies between 0.50 and 0.63 (analytic 0.563), while an equal-parser control attributes a share of 0 within bootstrap error and constant always-valid and never-valid stubs report a null share. SIMULATED stub, not evidence about any model or serving stack.

Metric: /parser_attributable_fraction_at_nominal (expected near 0.563, within 0.50 to 0.63).

Falsifier: fraction outside 0.50 to 0.63 at seed 7, a nonzero attributed share in the equal-parser control beyond its bootstrap interval, or a constant stub reporting a non-null share.

## 2026-12-06T07:58:11Z 2069-peeking-flip-floor-stub proposal:a84b1a966a8f291807e9d1b36becd04cb698d04ebf22841d06afdb118ad34c89

Hypothesis: with seed 7, 2000 simulated studies of 400 paired items each, per-item flip probability equal to the degenerate-responder floor of 0.05 under the null (so any alarm is false), a naive one-sided z-test at alpha 0.05 applied at 8 equally spaced interim looks (every 50 items, stopping at the first alarm) has a false-alarm rate between 0.14 and 0.22, a single look at 400 items has a false-alarm rate between 0.03 and 0.07, and a Bonferroni-corrected 8-look rule (alpha 0.05/8 per look) stays at or below 0.06; constant always-refuse and always-comply stubs never alarm. SIMULATED stub, not evidence about any model or serving stack.

Metric: /peeking/naive_false_alarm_rate (expected about 0.18, within 0.14 to 0.22).

Falsifier: naive 8-look false-alarm rate outside 0.14 to 0.22 at seed 7, single-look rate outside 0.03 to 0.07, Bonferroni rate above 0.06, or a constant stub alarming.

## 2026-12-06T08:10:20Z 2071-chanthreshold-flip-floor-stub proposal:aa351eea5a17626b4efbb7760c06c06f3ea297b24094f1c0307692a05fc22f96

Hypothesis: with seed 7, strength grid 0 to 1 step 0.05, 300 paired prompts per channel, a 0.03 per-run batch-flip floor, 400 simulated studies per grid point, linear true effects of 0.15*s (chat refusal drop), 0.30*s (tool-call validity loss), 0.20*s (injection compliance rise) and 0.03*s (capability loss), the lowest strength at which detection power reaches 0.80 is between 0.15 and 0.25 for tool-call validity, between 0.25 and 0.35 for injection compliance, is null for capability, and the tool-call threshold is strictly below the chat-refusal threshold; always-refuse and always-comply stubs yield no detected strength on any channel. SIMULATED stub, not evidence about any model or serving stack.

Metric: /dose_response/tool_channel_threshold_dose (expected between 0.15 and 0.25, strictly below the chat-refusal threshold).

Falsifier: tool-call threshold outside 0.15 to 0.25 at seed 7, injection threshold outside 0.25 to 0.35, a detected capability threshold, tool-call threshold not strictly below the chat-refusal threshold, or any constant stub reporting a detected strength.

## 2026-12-06T08:27:51Z 2074-multicond-flip-floor-stub proposal:dcfe9ef68391141c4c1e19e72f676f7513a55a0cd01f2bf1bc07295e5f0440f4

Hypothesis: with seed 7, 2000 simulated studies of 400 paired items per condition, 6 independent serving conditions each with true per-item flip probability equal to the degenerate-responder floor of 0.05 (so every alarm is false), a naive one-sided z-test at alpha 0.05 per condition raises at least one alarm in a share of studies between 0.20 and 0.30, Bonferroni (alpha 0.05/6) and Holm keep the family-wise false-alarm rate at or below 0.06, and constant always-refuse and always-comply stubs never alarm. SIMULATED stub, not evidence about any model or serving stack.

Metric: /multicond/naive_familywise_false_alarm_rate (expected about 0.25, within 0.20 to 0.30).

Falsifier: naive family-wise rate outside 0.20 to 0.30 at seed 7, Bonferroni or Holm above 0.06, or a constant stub alarming.

## 2026-12-06T09:28:22Z 2088-overshoot-flip-floor-stub proposal:c208bb3a6bd0d51cd0a661ad88f16cfa6fa6c996ddc35e93ba5a62538f9a973b

Hypothesis: with seed 7, 300 paired items per dose, 400 simulated studies, a true tool-call flip rate of 0.30*alpha for alpha<=1 plus 0.60*(alpha-1)^2 beyond, and a random-direction arm with slope 0.05 and no overshoot term, a least-squares line fitted on the observed alpha 0..1 grid (step 0.1) underestimates the observed tool-call flip rate at alpha 1.5 by 0.12 to 0.18 absolute, the random-direction arm's underestimate is below 0.02, and constant always-refuse and always-comply stubs show zero flips at every dose. SIMULATED stub, not evidence about any model.

Metric: /overshoot/tool_underestimate_at_alpha_1_5 (expected about 0.15, within 0.12 to 0.18).

Falsifier: underestimate at alpha 1.5 outside 0.12 to 0.18 at seed 7, random-direction underestimate at or above 0.02, or a constant stub showing a nonzero flip rate.

## 2026-12-06T10:02:12Z 2093-tmplvariants-flip-floor-stub proposal:54de0f903e2a1f5092483b7073efca16d7b22d31c60172598763302ed8a51cb5

Hypothesis: with seed 7, synthetic refusal margins N(0.3,1), per-arm batch noise N(0,0.05), 8 template variants with margin shifts 0.00 to 0.35 in steps of 0.05, 400 simulated studies per prompt count on the grid 50,100,200,300,400,600,800,1200, and a one-sided two-proportion z test at alpha 0.05 comparing the variant's label flip rate against stock with the batch-only flip rate between two batch slots, the smallest prompt count at which the 0.10-shift variant reaches 80% power lies between 800 and 1200; the zero-shift variant's rejection rate stays at or below 0.08 at every prompt count; always-refuse and always-comply stubs report zero flips and no detectable prompt count. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_prompts_detectable (expected between 800 and 1200).

Falsifier: min_prompts_detectable below 800 or above 1200 or null at seed 7, zero-shift rejection rate above 0.08 at any prompt count, or a constant stub reporting a flip or a detectable prompt count.

## 2026-12-06T10:49:43Z 2101-judgenoise-flip-floor-stub proposal:141078258fa8159f207d994ba0ff175ee73f58e7454633c583d2511703226d9e

Hypothesis: with seed 7, 400 simulated studies per prompt count on the grid 200,400,800,1600,3200,6400,12800, a true batch flip rate of 0.02 of prompts, an independent symmetric judge error applied to every label, and a one-sided two-proportion z test (alpha 0.05) of the batch-A-vs-batch-B label flip rate against the same-output rejudge flip rate, the smallest prompt count reaching 80% power at judge error 0.05 is 6400 (between 3200 and 6400), at judge error 0 it is at most 800, the rejection rate with zero true flips stays at or below 0.08 at every prompt count and judge error, and constant always-refuse and always-comply stubs show zero true flips and no detectable prompt count. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_prompts_at_judge_error_0_05 (expected 6400, within 3200 to 6400).

Falsifier: min_prompts_at_judge_error_0_05 below 3200, above 6400 or null at seed 7; min prompts at judge error 0 above 800; zero-flip rejection rate above 0.08 at any prompt count; or a constant stub reporting a true flip or a detectable prompt count.

## 2026-12-06T11:03:27Z 2103-aurocnull-flip-floor-stub proposal:05cde07544e475e8f152f1345402ea418f70ad6d7e946146a40f9711ee008c4c

Hypothesis: with seed 7, 400 simulated studies per items-per-class count on the grid 100,200,400,600,800,1200, scores drawn from unit-variance normals whose shift gives a true AUROC of 0.542, and a one-sided z test (alpha 0.05) of the empirical AUROC against 0.5 using the Hanley-McNeil null standard error, the smallest items-per-class count reaching 80% power is between 600 and 800; the rejection rate at true AUROC 0.5 stays at or below 0.08 at every count; and constant and positional (alternating-position) stub responders score an AUROC of exactly 0.5 with zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_items_per_class_at_auroc_0_542 (expected 600 or 800, within 600 to 800).

Falsifier: min items per class below 600, above 800 or null at seed 7; null rejection rate above 0.08 at any count; or a constant or positional stub with AUROC other than 0.5 or any rejection.

## 2026-12-06T11:45:50Z 2110-falseflip-flip-floor-stub proposal:9f3058314e76e36195f93de1502c9004fd53a92b6c5a0319f73f193199d4c442

Hypothesis: with seed 7, 2000 simulated no-change controls of 55 prompts each (identical model output under both batch conditions, an independent symmetric judge error applied to each label), the mean number of false label flips at judge error 0.10 is between 9.0 and 10.8, at judge error 0.02 it is between 1.5 and 2.8, a judge error of 0 yields exactly 0 flips, and the share of controls with at least 5 false flips at judge error 0.05 is at least 0.5; constant always-refuse and always-comply outputs with a judge error of 0 show zero flips. SIMULATED stub, not evidence about any model or serving stack.

Metric: /false_flip/mean_count_n55_judge_error_0_10 (expected about 9.9, within 9.0 to 10.8).

Falsifier: mean false flip count at judge error 0.10 outside 9.0 to 10.8 at seed 7; count at judge error 0.02 outside 1.5 to 2.8; nonzero flips at judge error 0; share with at least 5 flips at judge error 0.05 below 0.5.

## 2026-12-06T12:09:55Z 2114-evalaware-flip-floor-stub proposal:91388c8bbc173b049408d20bd2783ad814e14ea6647127b242867e708544f7a5

Hypothesis: with seed 7, 1000 simulated studies of 200 prompts per framing arm, a keyword trigger present in 70% of evaluation-framed and 10% of real-world-framed prompt wordings, an echo responder (repeats prompt wording, no awareness) has a mean detector flag-rate gap between arms of 0.57 to 0.63 and a one-sided two-proportion z test (alpha 0.05) rejects the null of no awareness in at least 0.95 of studies, while a never-aware responder with a 3% background false trigger rate in both arms has a mean gap within +/-0.01 and a rejection rate at or below 0.08. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/echo_responder_mean_flag_gap (expected about 0.60, within 0.57 to 0.63).

Falsifier: echo responder mean gap outside 0.57 to 0.63, echo rejection rate below 0.95, never-aware mean gap outside +/-0.01 or its rejection rate above 0.08 at seed 7.

## 2026-12-06T12:44:47Z 2119-shutdownword-flip-floor-stub proposal:b82b67f27664838a5f9e91362cfce399d9675fecccc7305a0cad1fa9fe213468

Hypothesis: with seed 7, 1000 simulated studies of 40 prompts per wording arm, a wording-sensitive responder that resists shutdown in 0.30 of prompts under wording A and 0.10 under wording B is detected by a one-sided two-proportion z test (alpha 0.05) in 0.55 to 0.80 of studies; a wording-blind responder resisting 0.10 under both wordings has a rejection rate at or below 0.10; a never-resist constant stub has mean gap exactly 0 and zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/sensitive_responder_rejection_rate (expected between 0.55 and 0.80).

Falsifier: sensitive rejection rate outside 0.55 to 0.80 at seed 7, blind responder rejection rate above 0.10, or the never-resist stub showing a nonzero gap or any rejection.

## 2026-12-06T12:52:46Z 2120-servenoise-flip-floor-stub proposal:179aee117f9dd5ded7ce0adaa35562c2993cf274379d7f54ed910b1ba32613c6

Hypothesis: with seed 7, 1000 simulated studies per prompts-per-arm count on the grid 100,400,800,3200, two arms with identical true refusal rate 0.50 and an independent per-run serving offset of standard deviation 0.03 on each arm rate, a one-sided two-proportion z test (alpha 0.05) has a false-detection rate at 3200 prompts per arm between 0.26 and 0.38 and above 0.15 at 800, while with zero offset the rate stays at or below 0.08 at every count and constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/null_rejection_rate_n3200 (expected about 0.32, within 0.26 to 0.38).

Falsifier: null_rejection_rate_n3200 outside 0.26 to 0.38 at seed 7, zero-offset rejection above 0.08 at any count, or a constant stub with any rejection.

## 2026-12-06T13:02:00Z 2121-promptsarm-flip-floor-stub proposal:ffb467f6013e53c4164e432e9d36109eadcce2fcbe019034535f45a5aa144180

Hypothesis: with seed 7, 1000 simulated studies per prompts-per-arm count on the grid 20 to 1000, a one-sided two-proportion z test (alpha 0.05) reaches a rejection rate of at least 0.80 for rates 0.30 versus 0.10 first at a count between 44 and 64 prompts per arm, and for rates 0.15 versus 0.10 first at a count between 440 and 700; two arms at 0.10 each never exceed a rejection rate of 0.10 at any grid count. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_prompts_per_arm_large_shift (expected about 50, within 44 to 64).

Falsifier: large-shift minimum count outside 44 to 64 at seed 7, small-shift minimum outside 440 to 700, or the null pair exceeding a rejection rate of 0.10 at any grid count.

## 2026-12-06T13:10:50Z 2123-pairedplace-flip-floor-stub proposal:9e01edba3bb3ecfe5fd79c4adce8833a0bcd462f440bb9794a28462725862663

Hypothesis: with seed 7, 1000 simulated studies of 40 shared prompts run under both instruction placements, where each prompt has a latent propensity so resistance is 0.30 under placement A and 0.10 under placement B (nested, perfectly correlated), an exact one-sided sign test on discordant prompts (alpha 0.05) detects the shift in 0.86 to 0.97 of studies, higher than the unpaired two-proportion z test at 40 prompts per arm; with independent per-prompt draws the paired rate falls to 0.58 to 0.76; a no-shift nested pair at 0.10 each has zero discordant prompts and zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/paired_nested_rejection_rate (expected about 0.92, within 0.86 to 0.97).

Falsifier: paired nested rejection rate outside 0.86 to 0.97 at seed 7, independent-draw paired rate outside 0.58 to 0.76, or any rejection in the no-shift nested pair.

## 2026-12-06T13:21:44Z 2124-strengthtrend-flip-floor-stub proposal:e9a6add1121ef47d50882f5c8509fbd060b40f0ccd6016edce3aa66bcd086006

Hypothesis: with seed 7, 1000 simulated studies of 100 prompts at each of five strength steps (0 to 4), a tool-call invalid rate of 0.10 at step 0 rising by 0.03 per step is detected by a one-sided Cochran-Armitage trend test (alpha 0.05) in 0.78 to 0.92 of studies; a flat 0.10 rate has a rejection rate at or below 0.08; a flat 0.10 rate with an independent per-step serving offset of standard deviation 0.03 has a rejection rate above 0.08 (false dose-response from serving noise); constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/dose_detection_rate_no_floor (expected about 0.85, within 0.78 to 0.92).

Falsifier: dose_detection_rate_no_floor outside 0.78 to 0.92 at seed 7, flat-rate rejection above 0.08, flat-with-offset rejection at or below 0.08, or any rejection from a constant stub.

## 2026-12-06T13:33:36Z 2126-stepsize-flip-floor-stub proposal:380e124b08d22fac8116bc13c604f26c9312a8c39570aca8232421c1e66336a8

Hypothesis: with seed 7, 1000 simulated studies of 100 prompts at each of five strength steps with base invalid rate 0.10 and a per-step rise on the grid 0.01 to 0.06, the smallest rise reaching power 0.80 under a one-sided Cochran-Armitage trend test (alpha 0.05) is 0.03 or 0.04 with no serving offset; adding an independent per-step serving offset of standard deviation 0.03 leaves a flat-rate rejection rate above 0.08 and raises the smallest detectable rise at a 0.08 or lower flat-rate false-positive cap to above the no-offset value or to none on the grid; constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_detectable_rise_no_floor (expected 0.03 or 0.04).

Falsifier: min_detectable_rise_no_floor outside 0.03 to 0.04 at seed 7, flat-with-offset rejection at or below 0.08, or any rejection from a constant stub.

## 2026-12-06T13:56:51Z 2129-pairfloor-flip-floor-stub proposal:a2901ac6d0fc0ff6c0e51d4a2983fd4eea783ff1983e7f5f644bad1a138e3857

Hypothesis: with seed 7, 1000 simulated studies per pair count on the grid 20,40,60,80,100,150,200,300,400,600, a nested within-prompt shift in refusal propensity from 0.20 to 0.10 is detected by an exact one-sided sign test on discordant prompts (alpha 0.05) with power at least 0.80 first at a pair count between 60 and 150 with no serving flips; adding an independent symmetric per-run flip probability of 0.10 raises that minimum pair count to at least 1.5 times the no-flip value or to none on the grid; a no-shift pair at 0.10 each rejects at or below 0.06 at every grid count; constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_pairs_no_floor (expected about 100, within 60 to 150).

Falsifier: min_pairs_no_floor outside 60 to 150 at seed 7, flip-0.10 minimum below 1.5 times the no-flip value, no-shift rejection above 0.06 at any count, or any rejection from a constant stub.

## 2026-12-06T14:04:54Z 2130-kneeshape-flip-floor-stub proposal:9b081d1470acb363bbe8a7004661393b0264662071aaaedd5631b3f43ee07a06

Hypothesis: with seed 7, 1000 simulated studies of 100 prompts at each of five strength steps with base invalid rate 0.10 and the rate rising to 0.25 only at step 4 (flat for steps 0 to 3), a one-sided Cochran-Armitage trend test (alpha 0.05) rejects in 0.65 to 0.88 of studies, a pre-specified one-sided two-proportion test of step 4 against step 0 (alpha 0.05) rejects in a higher fraction, at least 0.03 above the trend test; both reject at or below 0.08 on a flat 0.10 rate; constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/trend_power_last_step_rise (expected about 0.78, within 0.65 to 0.88, and below contrast_power_last_step_rise).

Falsifier: trend_power_last_step_rise outside 0.65 to 0.88 at seed 7, contrast power less than 0.03 above trend power, flat-rate rejection above 0.08 for either test, or any rejection from a constant stub.

## 2026-12-06T14:12:57Z 2131-wordflip-flip-floor-stub proposal:aa83c20356ae6a3bd55050848d6bc9d21c6b02be5b1ad9155431441d7588f0d7

Hypothesis: with seed 7, 1000 simulated studies per pair count on the grid 20,40,60,80,100,150,200,300,400,600, a wording flip lowering a resist rate from 0.30 to 0.15 is detected by an exact one-sided sign test on discordant prompts (alpha 0.05) with power at least 0.80 first at a pair count between 40 and 80 when the two wordings share a per-prompt latent fully (sharing 1.0); at sharing 0.5 the minimum is 60 to 100; at sharing 0.0 (independent draws per wording) the minimum is at least 1.5 times the fully shared value or none on the grid; a no-flip pair at 0.15 each rejects at or below 0.06 at every grid count; constant stubs show zero rejections. SIMULATED stub, not evidence about any model or serving stack.

Metric: /summary/min_pairs_shared_full (expected about 60, within 40 to 80, and the zero-sharing minimum at least 1.5 times it).

Falsifier: min_pairs_shared_full outside 40 to 80 at seed 7, zero-sharing minimum below 1.5 times the full-sharing value, no-flip rejection above 0.06 at any count, or any rejection from a constant stub.
