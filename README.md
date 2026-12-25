# DigiPeople HR data: 200 repaired cells, 735 employees kept

**Five impossible values pushed the average teamwork rating to 10.72 on a five-point scale. After cleaning it was 2.71, and no employee record was dropped.**

[Interactive case study (Indonesian)](https://diaznaufalargani.github.io/#karya-digipeople) · [Slide deck (PDF)](https://diaznaufalargani.github.io/berkas/digipeople.pdf)

![Average ratings before cleaning, between 10.00 and 24.55 on a five-point scale](images/averages.png)

| | |
| --- | --- |
| **Role** | Data preparation and method documentation in a team of five |
| **Tools** | Excel for the original cleaning, Python for the audit |
| **Data** | Simulated employee records, 735 rows and 27 columns |
| **Context** | Business Intelligence final project, fourth semester, Telkom University Surabaya |

My teammates built three Looker Studio dashboards from the cleaned workbook. I wrote this Python audit after the course to check my Excel work.

## What I found

| Problem | Cells | Treatment |
| --- | ---: | --- |
| Empty cells | 96 | Median for numbers, most common value for text |
| Inconsistent or unusable labels | 46 | Standardized, for example "M" to "Male" |
| Impossible numbers | 58 | Removed, then filled with the median |
| **Total** | **200** | In 19 of 27 columns |

The Python result matches the team's cleaned workbook in every cell. The counts per column are in [field_counts.csv](field_counts.csv).

![Columns with the most repairs, led by origin with 25 and gender with 24](images/columns.png)

## What I would do differently

Twenty-five employees had no usable city. The project rule gave them the most common one, so Madiun went from 72 to 97 employees. That increase is not real. I would label those 25 as "Unknown", keep a column that marks every filled cell, and compare dashboard totals with the source file before sharing them.

## Run it

The demo needs only Python 3.10 or newer.

```sh
python audit.py                  # demo on 5 invented records
python -m unittest               # 4 tests
```

For the notebook, install `requirements.txt` and save an authorized copy of the workbook as `data/employees.xlsx`. The rules in the script fit this exercise and are not general HR rules. The workbook is not in this repository.

| File | Content |
| --- | --- |
| [analysis.ipynb](analysis.ipynb) | Before and after comparison with charts |
| [audit.py](audit.py) | Repeats the cleaning and compares it with the reference |
| [test_audit.py](test_audit.py) | Checks the repair, a second pass, repeated IDs and the reference |

---

Diaz Naufal Argani · [LinkedIn](https://www.linkedin.com/in/diaz-naufal-argani-9aa937455/)
