-- NOT applied: discussion only (CSE 321 §4 / §5.6 arithmetic: ~19,000 grades per term)
CREATE TABLE grading_grade_p (
    LIKE grading_grade INCLUDING ALL,
    term_id bigint NOT NULL
) PARTITION BY LIST (term_id);

CREATE TABLE grading_grade_2026f PARTITION OF grading_grade_p
    FOR VALUES IN (3);
