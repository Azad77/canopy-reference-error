# Data provenance

`data/raw/` holds the seven input files, unmodified by the analysis. Intermediate tables go to
`results/tables/`; they are regenerable and are committed only so a reader can diff their run
against the reference run.

## La Selva, Costa Rica — verified, CC0

> Clark, David; Clark, Deborah; Kellner, James (2021). *Canopy height distributions and
> estimated above-ground biomass across a tropical rain forest landscape in Costa Rica,
> 1992–2018* [Dataset]. Dryad. https://doi.org/10.5061/dryad.fn2z34tst

Dryad applies a CC0 1.0 waiver to every deposit ("the Submitter grants Dryad irrevocable
permission to make the Dataset available to the public under a CC0 instrument"), so these
files are public domain and redistribution here is unrestricted. Citation is a scholarly
norm, and is given.

| File | Contents | Role |
|---|---|---|
| `Measurement_precision_of_1999_2018_canopy_heights_data.csv` | 2,451 same-point repeat pairs | The reference-error model: σ_ref, kurtosis, tail contribution, non-stationarity |
| `Canopy_heights_1999-2018.csv` | 81,083 gridded heights; 18 plots; 351 plot-years | Ceiling censoring, change detection |
| `Canopy_heights_1992.csv` | 617 rangefinder points, no ceiling | Truncation-bias control |
| `Estimated_Above-Ground_Biomass_1997-2018.xlsx` | 97,103 stem-years | Biomass dynamics and error attribution |
| `TRF_Canopy_heights_EAGB_readme_txt.txt` | — | The authors' own README: field protocol and column definitions |

## Trentino, Italian Alps — verified, CC0

> Dalponte, Michele; Frizzera, Lorenzo; Gianelle, Damiano (2019). *Data from: How to map
> forest structure from aircraft, one tree at a time* [Dataset]. Dryad.
> https://doi.org/10.5061/dryad.632dn89 — CC0 1.0 Universal, confirmed on the record.
>
> Article: Dalponte, M., Frizzera, L. & Gianelle, D. (2018). How to map forest structure from
> aircraft, one tree at a time. *Ecology and Evolution* 8, 5611–5618.
> https://doi.org/10.1002/ece3.4089

| File | Contents | Role | Origin |
|---|---|---|---|
| `pellizzano_itc_data.csv` | 680 delineated crowns, of which 568 matched to field trees; columns `PlotID, Height_m, CD_m, H_F_m, DBH_F_cm, AGB_F_kg` | The Alpine validation case | Same file name in the deposit above (30,781 bytes there) |
| `paneveggio_field_data.csv` | 1,174 field trees; columns `PlotID, Height_m, CD_m, DBH_cm, AGB_kg` | Independent allometry for the transfer test | Same file name in the deposit above (39,116 bytes there) |

The files are unmodified. Their sizes here are smaller than on Dryad only because the deposit
uses Windows (CRLF) line endings and `.gitattributes` stores text files with LF; the
difference equals the number of lines in each file.

An earlier version of this README attributed these two files to Dalponte & Coomes (2017),
Dryad doi:10.5061/dryad.hf5rh. That was wrong; the file names, sizes and schema match the
2019 deposit above.

## If a file ever comes from a restricted source

Remove it from `data/raw/`, add its name to `.gitignore`, and replace its row above with
download or request instructions plus its SHA-256 hash from `checksums.sha256`, so a reader
can obtain the identical file and verify it.

## Integrity

`checksums.sha256` records a SHA-256 hash for every file in `data/raw/`:

```bash
cd data/raw && sha256sum -c ../checksums.sha256
```

On Windows PowerShell: `Get-FileHash <file> -Algorithm SHA256`.

## Units caveat

`Estimated_Above-Ground_Biomass_1997-2018.xlsx` documents its values as **kg per stem**; they
are **Mg per stem**. See `docs/data-quality.md`. The notebook demonstrates and applies this.
