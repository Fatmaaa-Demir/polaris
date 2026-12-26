-- Compare plans only on a disposable local database. Dropping an index takes a lock
-- even inside a transaction; do not run this script on production or shared staging.
EXPLAIN (ANALYZE, BUFFERS)
SELECT g.*
FROM grading_grade g
JOIN catalog_enrollment e ON e.id = g.enrollment_id
WHERE e.student_id = (
    SELECT id FROM accounts_user WHERE email = 'elif.yildiz@polaris.test'
);

BEGIN;
DROP INDEX IF EXISTS grade_enrollment_idx;
EXPLAIN (ANALYZE, BUFFERS)
SELECT g.*
FROM grading_grade g
JOIN catalog_enrollment e ON e.id = g.enrollment_id
WHERE e.student_id = (
    SELECT id FROM accounts_user WHERE email = 'elif.yildiz@polaris.test'
);
ROLLBACK;
