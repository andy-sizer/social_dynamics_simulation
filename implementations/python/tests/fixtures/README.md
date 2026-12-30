# IBTrACS fixture provenance

`ibtracs_v04r01_haiyan_excerpt.csv` is a deliberately small excerpt of two
2013-11-07 observations for Haiyan (IBTrACS SID `2013306N07162`). The selected
fields are copied from the publicly browsable IBTrACS v04r01 record displayed
by Digital Typhoon / Center for Open Data in the Humanities:

- Record view: https://codh.ex.nii.ac.jp/digital-typhoon/ibtracs/2013306N07162/index.html.en
- NOAA/NCEI authoritative product and version documentation:
  https://www.ncei.noaa.gov/products/international-best-track-archive
- Dataset DOI: https://doi.org/10.25921/82ty-9e16

The Digital Typhoon record identifies NOAA IBTrACS as its source and reports
the v04r01 columns. This fixture is a row-level parser regression excerpt, not
a replacement for a direct download of the complete NOAA CSV. The raw NOAA
CSV download has not yet been archived in this repository. The fixture retains
the original source field names and units row; it intentionally contains only
the USA series fields needed to verify the parser's agency-specific coordinate
and intensity conversion path.

Selected series: `USA`, reporting agency `jtwc_wp`, track type `main`.
Original wind is in knots, pressure in mb, and radius of maximum winds in
nautical miles. The test verifies conversion to m/s, Pa and metres without
altering timestamps or geographic coordinates.

Accessed 30 December 2026. Cite Gahtan et al. (2024), *International Best Track
Archive for Climate Stewardship (IBTrACS) Project, Version 4r01*, NOAA NCEI,
DOI 10.25921/82ty-9e16.
