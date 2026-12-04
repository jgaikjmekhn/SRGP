# Structure-Aware Chest X-Ray Report Generation with Vision Language Models
## Overview

## Getting Started
### Installation
**1. Prepare the code and the environment**

**2. Prepare the dataset**

We follow the official MIMIC-CXR dataset split used in *Generating Radiology Reports via Memory-driven Transformer* (Chen et al., 2020). In that study, samples without corresponding radiology reports were excluded.

In addition, we exclude reports that do not contain both the findings and impression sections. To generate the JSON file containing the selected samples, run `create_json.py`.
