# Command line guide — solubility-ph-predictor

The exe and the Python module expose the same commands.

```powershell
.\dist\solubility-ph-predictor\solubility-ph-predictor.exe --help
python -m solubilityph.app --help
```

## Commands

| Command | Purpose |
|---|---|
| `demo` | Built-in demonstration as JSON |
| `functions` | List callable functions and signatures |
| `run --function NAME --arg K=V` | Call any function |
| `run --input job.json` | Read function and args from JSON |
| `batch --input rows.csv --output out.csv` | CSV batch processing |
| `report --result out.json --html report.html` | HTML report |
| `config --json template.json` | Input template |
| `examples` | Worked command examples for every function |
| `plot --result out.json --png chart.png` | Plot a numeric series |
| `interactive` | Function shell for repeated calls |
| `nca --times ... --conc ... --dose ...` | Non-compartmental analysis |
| `simulate --base ... --cv ...` | Monte Carlo simulation |
| `bootstrap --values ...` | Bootstrap confidence interval |
| `scale --ref ... --weight ...` | Allometric scaling |
| `proportionality --doses ... --values ...` | Dose proportionality |
| `validate --measured ... --nominal ...` | Assay validation |
| `about`, `version` | Provenance and version |

Use `--log run.log` for a log file and `--quiet` to silence console logging.

© 2026 S M Nazmuz Sakib <sakibpedia@gmail.com> — research use only.
