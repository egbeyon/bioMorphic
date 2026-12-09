# Experiment 004 — Stage 2 Gate Summary (real)

**Generated:** 2026-12-09T21:30:31Z  
**Seed:** `20261209` · **Permutations:** `10000` · **Bootstraps:** `2000`  
**Predictors:** AlphaMissense (78090 scores), PLMs: esm1v_t33_650M_UR90S_1, esm2_t33_650M_UR50D

## Confirmatory gates — `core_track` (BH denominator = 4)

| Gate | Status | p | BH q | Fires? |
|---|---|---|---|---|
| `gate1` | run | `0.77922` | `0.96901` | no |
| `gate2` | run | `0.96901` | `0.96901` | no |
| `gate3` | run | `0.55674` | `0.96901` | no |
| `gate4` | run | `0.00137` | `0.00547` | **YES** |

## Confirmatory gates — `g6pd_track` (BH denominator = 2)

| Gate | Status | p | BH q | Fires? |
|---|---|---|---|---|
| `gateG3` | run | `0.77286` | `0.77286` | no |
| `gateG4` | run | `0.00229` | `0.00457` | **YES** |

## Descriptive clinical-translation simulations (outside BH)

- `gate5` (diploid): AlphaMissense: spread=0.6291, esm1v_t33_650M_UR90S_1: spread=0.2805, esm2_t33_650M_UR50D: spread=0.4820
- `gateG5` (hemizygous_XY + diploid_XX): AlphaMissense: spread=0.2310, esm1v_t33_650M_UR90S_1: spread=0.1346, esm2_t33_650M_UR50D: spread=0.5843
