-- ============================================================
-- Hospital Patient Readmission Analysis
-- Dataset: Diabetes 130-US Hospitals (1999-2008)
-- Author: [Your Name]
-- ============================================================

-- ============================================================
-- SETUP: Create table (if loading into SQLite/PostgreSQL)
-- ============================================================

-- CREATE TABLE diabetic_data (
--     encounter_id       INTEGER PRIMARY KEY,
--     patient_nbr        INTEGER,
--     race               VARCHAR(20),
--     gender             VARCHAR(10),
--     age                VARCHAR(10),
--     admission_type_id  INTEGER,
--     discharge_disposition_id INTEGER,
--     admission_source_id INTEGER,
--     time_in_hospital   INTEGER,
--     num_lab_procedures INTEGER,
--     num_procedures     INTEGER,
--     num_medications    INTEGER,
--     number_outpatient  INTEGER,
--     number_emergency   INTEGER,
--     number_inpatient   INTEGER,
--     diag_1             VARCHAR(10),
--     diag_2             VARCHAR(10),
--     diag_3             VARCHAR(10),
--     number_diagnoses   INTEGER,
--     max_glu_serum      VARCHAR(10),
--     A1Cresult          VARCHAR(10),
--     change             VARCHAR(5),
--     diabetesMed        VARCHAR(5),
--     readmitted         VARCHAR(5)
-- );


-- ============================================================
-- SECTION 1: OVERVIEW & BASIC STATS
-- ============================================================

-- Q1. Total records and overall readmission breakdown
SELECT
    COUNT(*)                                          AS total_patients,
    SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_lt30,
    SUM(CASE WHEN readmitted = '>30' THEN 1 ELSE 0 END) AS readmitted_gt30,
    SUM(CASE WHEN readmitted = 'NO'  THEN 1 ELSE 0 END) AS not_readmitted,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS pct_readmitted_lt30
FROM diabetic_data;


-- Q2. Average hospital metrics overall
SELECT
    ROUND(AVG(time_in_hospital), 2)   AS avg_days_in_hospital,
    ROUND(AVG(num_medications), 2)    AS avg_medications,
    ROUND(AVG(num_lab_procedures), 2) AS avg_lab_procedures,
    ROUND(AVG(number_diagnoses), 2)   AS avg_diagnoses
FROM diabetic_data;


-- ============================================================
-- SECTION 2: READMISSION BY DEMOGRAPHICS
-- ============================================================

-- Q3. Readmission rate by age group
SELECT
    age,
    COUNT(*)                                          AS total,
    SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_30d,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY age
ORDER BY age;


-- Q4. Readmission rate by gender
SELECT
    gender,
    COUNT(*)                                          AS total,
    SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_30d,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
WHERE gender IN ('Male', 'Female')
GROUP BY gender;


-- Q5. Readmission rate by race
SELECT
    race,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
WHERE race != '?'
GROUP BY race
ORDER BY readmit_rate_pct DESC;


-- ============================================================
-- SECTION 3: CLINICAL FACTORS
-- ============================================================

-- Q6. Top 15 primary diagnoses by 30-day readmission count
SELECT
    diag_1                                            AS primary_diagnosis,
    COUNT(*)                                          AS total_cases,
    SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) AS readmitted_30d,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY diag_1
ORDER BY readmitted_30d DESC
LIMIT 15;


-- Q7. Does A1C result affect readmission?
SELECT
    A1Cresult,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY A1Cresult
ORDER BY readmit_rate_pct DESC;


-- Q8. Impact of number of medications on readmission
--     Bucket medications into ranges for cleaner insight
SELECT
    CASE
        WHEN num_medications BETWEEN 1  AND 10 THEN '1-10 meds'
        WHEN num_medications BETWEEN 11 AND 20 THEN '11-20 meds'
        WHEN num_medications BETWEEN 21 AND 30 THEN '21-30 meds'
        ELSE '30+ meds'
    END                                               AS medication_bucket,
    COUNT(*)                                          AS total,
    ROUND(AVG(time_in_hospital), 2)                   AS avg_stay_days,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY medication_bucket
ORDER BY readmit_rate_pct DESC;


-- Q9. Prior inpatient visits vs readmission
--     Patients who've been admitted before are higher risk
SELECT
    number_inpatient                                  AS prior_inpatient_visits,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY number_inpatient
ORDER BY number_inpatient;


-- ============================================================
-- SECTION 4: OPERATIONAL / HOSPITAL FACTORS
-- ============================================================

-- Q10. Readmission by discharge disposition
--      (1=home, 2=short-term hospital, 3=SNF, 6=home w/ health service, etc.)
SELECT
    discharge_disposition_id,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY discharge_disposition_id
ORDER BY readmit_rate_pct DESC
LIMIT 10;


-- Q11. Readmission by admission type
--      (1=emergency, 2=urgent, 3=elective, etc.)
SELECT
    admission_type_id,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY admission_type_id
ORDER BY admission_type_id;


-- Q12. Time in hospital vs readmission (bucketed)
SELECT
    CASE
        WHEN time_in_hospital <= 2 THEN '1-2 days'
        WHEN time_in_hospital <= 5 THEN '3-5 days'
        WHEN time_in_hospital <= 8 THEN '6-8 days'
        ELSE '9+ days'
    END                                               AS stay_length,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY stay_length
ORDER BY readmit_rate_pct DESC;


-- ============================================================
-- SECTION 5: ADVANCED / COMPOSITE QUERIES
-- ============================================================

-- Q13. High-risk patient profile
--      Elderly + emergency admission + multiple prior visits
SELECT
    age,
    admission_type_id,
    number_inpatient                                  AS prior_admissions,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
WHERE age IN ('[70-80)', '[80-90)', '[90-100)')
  AND admission_type_id = 1
GROUP BY age, admission_type_id, number_inpatient
HAVING COUNT(*) > 10
ORDER BY readmit_rate_pct DESC
LIMIT 15;


-- Q14. Diabetes medication change and its effect on readmission
SELECT
    diabetesMed                                       AS on_diabetes_med,
    change                                            AS medication_changed,
    COUNT(*)                                          AS total,
    ROUND(100.0 * SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) / COUNT(*), 2)
                                                      AS readmit_rate_pct
FROM diabetic_data
GROUP BY diabetesMed, change
ORDER BY readmit_rate_pct DESC;


-- Q15. Patients readmitted multiple times
--      (same patient_nbr appearing more than once with readmitted = '<30')
SELECT
    patient_nbr,
    COUNT(*)                                          AS total_encounters,
    SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) AS times_readmitted_30d,
    MAX(time_in_hospital)                             AS max_stay_days,
    MAX(num_medications)                              AS max_medications
FROM diabetic_data
GROUP BY patient_nbr
HAVING SUM(CASE WHEN readmitted = '<30' THEN 1 ELSE 0 END) >= 2
ORDER BY times_readmitted_30d DESC
LIMIT 20;
