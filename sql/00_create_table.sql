-- Athena DDL. Run once, after setting the query result location in Athena settings.
-- Replace YOUR_BUCKET with your bucket name. LOCATION must be the folder, not the file.
CREATE DATABASE IF NOT EXISTS diabetes;

CREATE EXTERNAL TABLE IF NOT EXISTS diabetes.diabetes_clean (
  encounter_id                 bigint,
  patient_nbr                  bigint,
  race                         string,
  gender                       string,
  age                          string,
  admission_type_id            bigint,
  discharge_disposition_id     bigint,
  admission_source_id          bigint,
  time_in_hospital             bigint,
  payer_code                   string,
  medical_specialty            string,
  num_lab_procedures           bigint,
  num_procedures               bigint,
  num_medications              bigint,
  number_outpatient            bigint,
  number_emergency             bigint,
  number_inpatient             bigint,
  diag_1                       string,
  diag_2                       string,
  diag_3                       string,
  number_diagnoses             bigint,
  max_glu_serum                string,
  a1cresult                    string,
  metformin                    string,
  repaglinide                  string,
  nateglinide                  string,
  chlorpropamide               string,
  glimepiride                  string,
  acetohexamide                string,
  glipizide                    string,
  glyburide                    string,
  tolbutamide                  string,
  pioglitazone                 string,
  rosiglitazone                string,
  acarbose                     string,
  miglitol                     string,
  troglitazone                 string,
  tolazamide                   string,
  examide                      string,
  citoglipton                  string,
  insulin                      string,
  glyburide_metformin          string,
  glipizide_metformin          string,
  glimepiride_pioglitazone     string,
  metformin_rosiglitazone      string,
  metformin_pioglitazone       string,
  change                       string,
  diabetesmed                  string,
  readmitted                   string,
  admission_type_desc          string,
  discharge_disposition_desc   string,
  admission_source_desc        string,
  readmit_30                   tinyint
)
STORED AS PARQUET
LOCATION 's3://YOUR_BUCKET/clean/';

-- Sanity check: should return 99343
-- SELECT COUNT(*) FROM diabetes.diabetes_clean;
