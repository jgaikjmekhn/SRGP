import os
import json
import pandas as pd
from tqdm import tqdm

from sections_parser import section_text, custom_mimic_cxr_rules

MIMIC-CXR_ROOT = "Enter your MIMIC-CXR path"
OUTPUT_PATH = "Enter your output json file path"
metadata_path = "Enter your MIMIC-CXR metadata.csv path"
split_path = "Enter your MIMIC-CXR split.csv path"

metadata = pd.read_csv(metadata_path)
split_df = pd.read_csv(split_path)

# split CSV を基準に結合 -> split CSV の行順が保たれる
df = split_df[["dicom_id", "split"]].merge(
    metadata[["dicom_id", "subject_id", "study_id"]],
    on="dicom_id",
    how="left",
    sort=False
)

missing_meta = df["subject_id"].isna().sum()
if missing_meta > 0:
    print("WARNING: metadata に無い dicom_id:", missing_meta)
    df = df.dropna(subset=["subject_id", "study_id"]).reset_index(drop=True)

df["subject_id"] = df["subject_id"].astype(int)
df["study_id"] = df["study_id"].astype(int)

def get_image_path(row):
    subject_id = str(row["subject_id"])
    study_id = str(row["study_id"])
    dicom_id = str(row["dicom_id"])

    return os.path.join(
        "p" + subject_id[:2],
        "p" + subject_id,
        "s" + study_id,
        dicom_id + ".jpg"
    )

df["image_path"] = df.apply(get_image_path, axis=1)

CUSTOM_NAMES, CUSTOM_INDICES = custom_mimic_cxr_rules()

def list_rindex(l, s):
    return len(l) - l[-1::-1].index(s) - 1

def clean(t):
    return " ".join(t.split())

def load_report_raw(subject_id, study_id):
    path = os.path.join(
        REPORT_ROOT,
        "files",
        "p" + str(subject_id)[:2],
        "p" + str(subject_id),
        "s" + str(study_id) + ".txt"
    )
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return f.read()          

def extract_findings_impression(raw_text, study_id):
    key = "s" + str(study_id)

    if key in CUSTOM_INDICES:
        return "", ""

    sections, names, _ = section_text(raw_text)

    def last_of(name):
        if name in names:
            return clean(sections[list_rindex(names, name)])
        return ""

    return last_of("findings"), last_of("impression")

study_cache = {}

def get_study_sections(subject_id, study_id):
    key = (subject_id, study_id)
    if key in study_cache:
        return study_cache[key]

    raw = load_report_raw(subject_id, study_id)
    if raw is None:
        study_cache[key] = None
        return None

    study_cache[key] = extract_findings_impression(raw, study_id)
    return study_cache[key]

annotations = {
    "train": [],
    "val": [],
    "test": []
}

skipped_no_report = 0
skipped_bad_split = 0
skipped_no_both = 0

for row in tqdm(df.itertuples(index=False), total=len(df), desc="Processing images"):

    subject_id = row.subject_id
    study_id = row.study_id
    dicom_id = row.dicom_id
    split = row.split

    # validate -> val
    if split == "validate":
        split = "val"

    if split not in annotations:
        skipped_bad_split += 1
        continue

    result = get_study_sections(subject_id, study_id)
    if result is None:
        skipped_no_report += 1
        continue

    findings, impression = result

    if not findings or not impression:
        skipped_no_both += 1
        continue

    item = {
        "id": str(dicom_id),
        "study_id": str(study_id),
        "subject_id": str(subject_id),
        "split": split,
        "image_path": row.image_path,
        "findings": findings,
        "impression": impression
    }

    annotations[split].append(item)

os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(annotations, f, indent=2, ensure_ascii=False)

total_out = 0
for split, items in annotations.items():
    print(split, len(items))
    total_out += len(items)

print("JSON samples:", total_out)
print("JSON created:", OUTPUT_PATH)
