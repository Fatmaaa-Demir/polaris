SELECT format('SELECT %L AS table_name, count(*) AS rows FROM %I.%I', c.relname, n.nspname, c.relname)
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind IN ('r', 'm')
ORDER BY c.relname \gexec

SELECT c.relname AS table_name,
       (SELECT count(*) FROM information_schema.columns col
        WHERE col.table_schema = n.nspname AND col.table_name = c.relname) AS columns,
       pg_size_pretty(pg_relation_size(c.oid))        AS data_size,
       pg_size_pretty(pg_indexes_size(c.oid))         AS index_size,
       pg_size_pretty(pg_total_relation_size(c.oid))  AS total
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relkind IN ('r', 'm')
ORDER BY pg_total_relation_size(c.oid) DESC;
