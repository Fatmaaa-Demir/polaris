-- Proof for index on grading_grade.enrollment_id (safe on staging: DDL rolls back)
EXPLAIN (ANALYZE, BUFFERS)
SELECT g.*
FROM grading_grade g
JOIN catalog_enrollment e ON e.id = g.enrollment_id
WHERE e.student_id = (
    SELECT id FROM accounts_user WHERE email = 'elif.yildiz@demo.polaris'
);

BEGIN;
DROP INDEX IF EXISTS grade_enrollment_idx;
EXPLAIN (ANALYZE, BUFFERS)
SELECT g.*
FROM grading_grade g
JOIN catalog_enrollment e ON e.id = g.enrollment_id
WHERE e.student_id = (
    SELECT id FROM accounts_user WHERE email = 'elif.yildiz@demo.polaris'
);
ROLLBACK;
