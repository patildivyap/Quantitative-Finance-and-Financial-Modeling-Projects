-- Only include loans with a full year of follow up
SELECT loan_id, year, dti, utilization, late_count, years_on_file, default12
FROM loans
WHERE followup_months >= 12 AND default12 IN (0, 1)
ORDER BY year, loan_id;
