# RC Circuit Analysis

This project analyses RC low- and highpass filters.

---

## Overview

Describe the purpose of the project.
This project looks at how RC - and highpass filters work from experimental data that are analysed using python code. It includes both a frequency (Bode plot) and a time-domain analysis.

---

## Repository Structure

```text
RC-filter-analysis/

├── data/

│   ├── high_pass_phase.csv

│   ├── low_pass_phase.csv

│   ├── time_analysis_1000ohm_hz500.csv

│   ├── time_analysis_51100ohm_hz500.csv

├── frequency_response_analysis.py

├── time_domain_analysis.py

├── requirements.txt

└── README.md

```

---

## Scripts

### `frequency_response_analysis.py`

Description:

- Loads frequency-response measurement data

- Calculates gain and phase shift

- Generates Bode plots

Input:

- `data/high_pass_phase.csv`

- `data/low_pass_phase.csv`

Output:

- Bode plot

---

### `time_domain_analysis.py`

Description:

- Loads time-domain measurement data

- Plots terminal voltage and capacitor voltage

Input:

- `data/time_analysis_1000ohm_hz500.csv`

- `data/time_analysis_51100ohm_hz500.csv`

Output:

- Plot of Terminal voltage and Capacitor voltage

---

## Data

The measurement data used in this project is located in the `data/` directory.

| File | Description |

|--------|--------|

| `file1.csv` | Add description |

| `file2.csv` | Add description |

| `file3.csv` | Add description |

| `file4.csv` | Add description |

---

## Installation

Clone the repository:

```bash

git clone https://github.com/GamBridge/RC-filter-analysis.git

```

Move into the project directory:

```bash

cd RC-filter-analysis

```

Install dependencies:

```bash

pip install -r requirements.txt

```

---

## Usage

Run the frequency-domain analysis:

```bash

python frequency_response_analysis.py

```

Run the time-domain analysis:

```bash

python time_domain_analysis.py

```

---

## Results

Briefly summarize what the project demonstrates.

Example:

- ...

* ...

---

## Report

The associated report can be found in:

```text

report/

```

or

A PDF version of the report accompanies the repository submission.

---

## Author

Gustav Ambrosius Horn Petersen

Department of ...

Aalborg University

---

## Course Information

Course: Add course name

Semester: Add semester

Year: Add year

Supervisor: Add supervisor name