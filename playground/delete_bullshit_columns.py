SELECT string_agg(DISTINCT 'ALTER TABLE mytb DROP COLUMN ' || quote_ident(column_name), '; ')
FROM information_schema.columns
WHERE table_name = 'mytb' AND column_name !~* 'id|xxx';
