# Failure demo

**What I did:** set a wrong source password in .env and ran `python src/main.py`.

**What happened:** the pipeline retried 3 times (5 seconds apart), then stopped with exit code 1. The warehouse was not changed.

**Log excerpt:**
(paste the lines here)

**Recovery:** restored the correct password and re-ran. The run completed. The watermarks only move after a table loads fully, and each batch is delete-then-insert, so a failed run leaves no partial or duplicate data.

PS C:\Users\USER\Documents\retail-data-platform> Get-Content logs\pipeline.log -Tail 25
2026-12-14 11:17:22,042 | INFO | warehouse connection OK
2026-12-14 11:17:22,764 | INFO | categories: mode=full read=8 staging_total=8 time=0.7s
2026-12-14 11:17:23,515 | INFO | products: mode=full read=48 staging_total=48 time=0.7s
2026-12-14 11:17:24,003 | INFO | customers: mode=incremental read=1 staging_total=310 time=0.5s
2026-12-14 11:17:24,698 | INFO | addresses: mode=incremental read=1 staging_total=465 time=0.7s
2026-12-14 11:17:25,155 | INFO | orders: mode=incremental read=10 staging_total=1500 time=0.5s
2026-12-14 11:17:25,644 | INFO | order_items: mode=incremental read=15 staging_total=3651 time=0.5s
2026-12-14 11:17:26,196 | INFO | payments: mode=incremental read=10 staging_total=1583 time=0.6s
2026-12-14 11:17:26,197 | INFO | Run finished successfully: rows_read=93 time=7.4s
2026-12-14 11:22:59,035 | INFO | Run started
2026-12-14 11:23:01,720 | WARNING | source connection: attempt 1/3 failed - (psycopg2.OperationalError) connection to server at "aws-1-eu-central-1.pooler.supabase.com" (3.65.151.229), port 5432 failed: FATAL:  password authentication failed for user "usr_readonly". Retrying in 5s
2026-12-14 11:23:09,473 | WARNING | source connection: attempt 2/3 failed - (psycopg2.OperationalError) connection to server at "aws-1-eu-central-1.pooler.supabase.com" (3.65.151.229), port 5432 failed: FATAL:  password authentication failed for user "usr_readonly". Retrying in 5s
2026-12-14 11:23:16,950 | ERROR | source connection: failed after 3 attempts - (psycopg2.OperationalError) connection to server at "aws-1-eu-central-1.pooler.supabase.com" (3.65.151.229), port 5432 failed: FATAL:  password authentication failed for user "usr_readonly"
2026-12-14 11:23:16,951 | ERROR | Run FAILED after 17.9s: (psycopg2.OperationalError) connection to server at "aws-1-eu-central-1.pooler.supabase.com" (3.65.151.229), port 5432 failed: FATAL:  password authentication failed for user "usr_readonly"
2026-12-14 11:26:15,304 | INFO | Run started
2026-12-14 11:26:18,228 | INFO | source connection OK
2026-12-14 11:26:18,281 | INFO | warehouse connection OK
2026-12-14 11:26:18,859 | INFO | categories: mode=full read=8 staging_total=8 time=0.6s
2026-12-14 11:26:19,339 | INFO | products: mode=full read=48 staging_total=48 time=0.5s
2026-12-14 11:26:19,797 | INFO | customers: mode=incremental read=1 staging_total=310 time=0.5s
2026-12-14 11:26:20,225 | INFO | addresses: mode=incremental read=1 staging_total=465 time=0.4s
2026-12-14 11:26:20,656 | INFO | orders: mode=incremental read=10 staging_total=1500 time=0.4s
2026-12-14 11:26:21,072 | INFO | order_items: mode=incremental read=15 staging_total=3651 time=0.4s
2026-12-14 11:26:21,504 | INFO | payments: mode=incremental read=10 staging_total=1583 time=0.4s
2026-12-14 11:26:21,504 | INFO | Run finished successfully: rows_read=93 time=6.2s