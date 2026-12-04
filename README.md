# Structure-Aware Chest X-Ray Report Generation with Vision Language Models
## Overview

## Getting Started
### Installation
**1. Prepare the code and the environment**

**2. Prepare the dataset**

MIMIC-CXR: you can download the images and reports from [official website](https://physionet.org/content/mimic-cxr-jpg/2.0.0/).

We follow the official MIMIC-CXR dataset split used in *Generating Radiology Reports via Memory-driven Transformer* (Chen et al., 2020). In that study, samples without corresponding radiology reports were excluded.

In addition, we exclude reports that do not contain both the findings and impression sections. To generate the JSON file containing the selected samples, run `create_json.py`.


## Acknowledgements

This project uses code from the MIMIC-CXR repository developed by the MIT Laboratory for Computational Physiology (MIT-LCP).

Source: https://github.com/MIT-LCP/mimic-cxr

The original code is distributed under the MIT License.
