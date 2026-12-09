# Cloud-top generating cells during SAIL and SPLASH

Analysis notebooks for identifying cloud-top generating cell (CTGC) candidates in KAZR observations near Gothic, Colorado, and examining their occurrence, temperature, environmental conditions, and radar signatures below the cells across the winters of 2021–2022 and 2022–2023.

This repository contains **code only**. Raw measurements, HRRR profiles, generated catalogs, and figures are not redistributed here. The notebooks have been cleared of saved outputs.

## Workflow

Run the notebooks from this repository directory in the following order. `00_ANALYZE_CTGC_detection1.ipynb` is run separately for each winter by changing `CONFIG['start']` and `CONFIG['end']`. The plotting notebooks read the date-stamped output folders from both runs.

| Notebook | Purpose |
|---|---|
| `00_ANALYZE_CTGC_detection1.ipynb` | Screen KAZR data, detect CTGCs, match profiles and water paths, and write candidate, cloud-time, and cloud-event catalogs |
| `11_PLOT_storm_occurrence.ipynb` | Compare cloud-event occurrence across winters |
| `21_PLOT_CTGC_climatology.ipynb` | CTGC occurrence, geometry, and day–night analysis |
| `31_PLOT_CTGC_temperature.ipynb` | Temperature, ice water path, and liquid water path analyses |
| `40_VALIDATE_HRRR_temperature.ipynb` | Compare radiosonde and HRRR profiles |
| `51_PLOT_ENVIRONMENT.ipynb` | Environmental gradients, shear, and humidity |
| `52_PLOT_STORM_WIND_IVT.ipynb` | Cloud-event wind-direction and integrated-vapor-transport summaries; uses `storm_wind_ivt.py` |

## Setup

Use Python with the packages in `requirements.txt`. The detection notebook also calls the NetCDF `nccopy` command-line utility. Set the input paths near the top of the notebooks to your local KAZR, radiosonde, interpolated-sounding, HRRR, IWP, and LWP data directories. The packaged notebooks retain the original data paths as examples; they must be changed for another computer. Launch Jupyter from this repository directory so `Path.cwd()` points to the project.

The detection notebook writes into `outputs/<start>_<end>/`. It requires substantial memory for multi-month time–height arrays; processing an entire winter may need a high-memory machine. The code is an observational analysis and its radar categories denote supporting evidence, not direct measurements of vertical air velocity or proof of ice production within each cell.

## Data and citation

The KAZR, radiosonde, and microwave-radiometer observations are available through the [ARM Data Center](https://adc.arm.gov/discovery/results/site_code::guc/start_date::2021-09-01/end_date::2023-06-15). SPLASH resources are listed in the [SPLASH Zenodo community](https://zenodo.org/communities/splash). Cite the underlying data products and the associated paper when reusing this code. The HRRR and derived IWP files must be obtained from their respective providers; access to the authors' local copies is not implied by this repository.

No license has been added pending the authors' choice of reuse terms.
