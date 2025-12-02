

drop schema if exists test_schema cascade;

create schema if not exists test_schema;

drop table if exists test_schema.users;

create table test_schema.users (
	user_id bigserial primary key
	,username text
	,data text
);












--sleep 15
--
--psql postgresql://postgres:postgres@postgres-host1:5432/postgres -a -f init_postgres.sql
--
--psql postgresql://postgres:postgres@10.103.22.77:5432/postgres -a -f init_postgres.sql
--
--
--psql postgresql://postgres:postgres@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/postgres -a -f init_postgres.sql
--
--
--psql postgresql://postgres:postgres@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/postgres -U postgres -c "select 1"
--
--psql postgresql://root:root@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/test_db -U root -c "select 1"
--
--
--psql postgresql://root:root@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/test_db -U root -c "select 1"
--
--psql postgresql://root:root@$POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT/test_db -U root -c "select * from test_db.users limit 3"

--psql postgresql://root:root@10.244.0.17:5432/test_db -U root -c "select 1"
--
--
--
--
--
--
--psql postgresql://postgres:postgres@10.244.0.17:5432/postgres -c "create user root with password 'root'"
--
--psql postgresql://postgres:postgres@10.244.0.17:5432/postgres -c "create database test_db owner root"
--
--
--
--
--psql -U postgres -c \"create user root with password '$ROOT_PASSWORD';\"; psql -U postgres -c \"create database test_db owner root;\" "]
--
--
--
--
--
--
--
--echo "host    all    all    0.0.0.0/0     md5" >> $PGDATA/pg_hba.conf
--su postgres -c '/usr/bin/pg_ctlcluster reload'
--
--psql -U postgres -c 'SELECT pg_reload_conf();'
--
--curl $POSTGRES_SERVICE_SERVICE_HOST:$POSTGRES_SERVICE_SERVICE_PORT
--
--
--psql -U postgres -c "create user root with password 'root';"
--
--psql -U postgres -c "create database test_db owner root;"
--
--
--psql -U postgres -c "alter user root password '$POSTGRES_PASSWORD';"
--
--psql -U root -d test_db -c "select 1"

