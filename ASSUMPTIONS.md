# Assumptions

- SQLite or Parquet storage can be added after the first real source pair is selected.
- The initial AIS adapter uses a common column contract; source-specific column mappings must be confirmed from the downloaded file headers.
- `nearest_record` is a transparent baseline projection method. Interpolation and dead reckoning require adjacent reports and should be added before production evaluation.
- Unverified source terms block commercial and export features.
- The Phase 1 live AIS prototype stores the seven-day retention window in memory
  because this repository does not yet include a database or migration layer.
- Simulator positions are development fixtures, not measured vessel activity;
  no accuracy or coverage metric is inferred from them.
