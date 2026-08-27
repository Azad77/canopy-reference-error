# Data-quality notes

## Biomass units are Mg per stem, not kg per stem

The biomass workbook documents above-ground biomass in kilograms per stem. Three independent
lines of evidence show the values are megagrams per stem:

1. The file minimum, 0.0258, reproduces the Brown allometry at exactly 10 cm DBH — the
   smallest recorded stem — when read in Mg.
2. Summing stems to plot level under the Mg reading gives ~164 Mg ha⁻¹, matching published
   La Selva estimates. Under the kg reading the plots would carry ~0.16 Mg ha⁻¹.
3. The implied stem masses under the kg reading are physically impossible for canopy trees.

The notebook asserts and tests this rather than assuming it, and all downstream biomass
numbers use the Mg interpretation.

## Instrument ceiling

Canopy heights in the 1999–2018 grid were measured with a 15 m telescopic pole; 85.4% of grid
points exceed that ceiling and are censored. The 1992 transect data (617 points) were measured
with a rangefinder and carry no ceiling, which is what makes the truncation bias measurable:
mean 21.9 m uncensored against 14.1 m seen through the ceiling, a 35.6% depression.

Consequence: above 15 m the error model is empirically unconstrained. Applying σ_ref to taller
canopies — including the Alpine decomposition, where most trees exceed 15 m — is an
extrapolation, and is labelled as such.

## Gross errors and quality control

1.0% of repeat pairs differ by more than 2 m and contribute 75% of the error variance. These
are undetectable in single measurements by construction: only repetition reveals them. A
product validator holding someone else's inventory data therefore cannot apply the QC that
would remove them, and cannot know what fraction remains. Quantifying the tail is what makes
that invisible fraction estimable.
