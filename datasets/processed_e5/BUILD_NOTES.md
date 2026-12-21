# E5 build notes

Attempt 1 (v1 resolver, stopped after Cli-1..15): dominant oracle exclusion = unresolved_focal (e.g. Cli-1: 6 of 6 instances). No label inspected.
Attempt 2: GO_TYPE_AWARE=1, GO_MUTANTS=0, all active bugs of Cli, Csv, Codec.

Attempt 2 result (counts only): bugs ok Cli 26/39, Csv 9/16, Codec 12/18; 264 raw oracles; oracle-level exclusions: unresolved_focal 85, not_reached 24, error_on_fixed 21, side_effect_mismatch 3; focal resolution: receiver-class 78, test-name-convention 88, type-aware 98.
