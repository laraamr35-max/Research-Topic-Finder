# Domain starting checklist: solar and space physics

Extend this for the actual topic. Every factual statement still needs a verified reference.

## Quantities and conventions to pin down
- Sunspot number: which series and version (SILSO v2.0 recalibrated series), monthly vs smoothed (13-month), naming used consistently (SSN).
- Solar radio flux F10.7: observed vs adjusted, monthly means, measurement site changes.
- Geomagnetic indices: aa, Ap, Dst and the like, with their station sets and known inhomogeneities; use only indices that the study actually works with.
- Interplanetary magnetic field and solar wind: OMNI data, polarity definitions (toward/away), sector structure.
- Solar cycle numbering, dates of minima and maxima, cycle amplitude and length definitions.
- Hemispheric data (north/south) and how hemispheres are separated.

## Data sources to verify before use
SILSO (sunspot numbers), NOAA SWPC and NCEI (indices, F10.7, forecasts), NASA OMNIWeb (IMF and solar wind), Wilcox Solar Observatory (polar fields), ISGI/GFZ (geomagnetic indices), plus whatever the literature plan finds for the specific topic.

## Typical methods in this field
Precursor methods (activity at minimum predicting the next cycle), spectral and wavelet analysis, regression and curve-fitting, dynamo-based and flux-transport models, machine learning forecasts, seasonal and semiannual effects (equinoctial and Russell-McPherron effects), phase and cycle-shape analyses.

## Field-specific cautions
- Few independent cycles: the effective sample size is the number of cycles, not the number of months. State it.
- Overlapping or smoothed series create strong autocorrelation; use block methods and cycle-aware splits.
- Smoothing near the end of a series changes the values; do not validate on partially smoothed points.
- Check whether a "gap" is already covered by a recent cycle-25 forecasting paper or a recent precursor-skill study.
- Precursors derived from data at or after the target cycle's start are leakage for a prediction claim.
