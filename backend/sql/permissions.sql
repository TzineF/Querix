CREATE ROLE sqlagent_reader
WITH LOGIN PASSWORD 'replace_with_your_password';


GRANT CONNECT ON DATABASE shop
TO sqlagent_reader;

GRANT USAGE ON SCHEMA public
TO sqlagent_reader;

GRANT SELECT ON ALL TABLES IN SCHEMA public
TO sqlagent_reader;