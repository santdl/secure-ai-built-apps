# Performance and reliability review checklist

Required for Tier 2 and Tier 3. AI-built applications are usually developed
by one person with a few dozen rows of sample data. The defects below appear
when the twentieth user signs in or the table reaches a hundred thousand rows.

## Database

- [ ] PERF-01 No query inside a loop (N+1). Lists are loaded with joins or batched queries. *Verify: enable query logging in staging and count queries per page.*
- [ ] PERF-02 Every list view is paginated or limited on the server. No endpoint returns an unbounded table.
- [ ] PERF-03 Columns used in filters, joins and row-level security policies are indexed. *Verify: `EXPLAIN ANALYZE` on the main queries with production-scale data.*
- [ ] PERF-04 Aggregations run in the database, not by loading rows into application memory.
- [ ] PERF-05 Connections are pooled and released. The pool size times the number of workers does not exceed the database connection limit.
- [ ] PERF-06 Multi-step writes are in one transaction. Concurrent edits of the same record are handled (optimistic locking or an explicit rule) instead of last-write-wins by accident.
- [ ] PERF-07 Schema changes are versioned migrations that can run without taking the application offline.

## Integrations

- [ ] PERF-08 Every outbound call (ERP, APIs, AI services) has a timeout, a bounded retry with backoff, and a defined behavior when the other system is down.
- [ ] PERF-09 Data copied from a system of record has one direction of truth, a visible "last synchronized" time and a reconciliation check. The application does not become a second, diverging source of the same numbers.
- [ ] PERF-10 Synchronization and other long tasks run outside the web request (scheduled job or queue), are idempotent, and do not overlap with themselves.
- [ ] PERF-11 Calls to rate-limited or paid services are cached or throttled, with a spending limit.

## Application

- [ ] PERF-12 The application runs under a production server with more than one worker, not the framework's development server.
- [ ] PERF-13 No state is kept in process memory or on the container's filesystem that must survive a restart or be shared between workers. Sessions, uploads and caches are designed for that.
- [ ] PERF-14 Large exports and reports are streamed or generated in the background.
- [ ] PERF-15 Container memory and CPU limits are set, and the application has been observed to stay within them under load.

## Load and recovery

- [ ] PERF-16 The main pages respond within the target in the spec with production-scale data and the expected number of concurrent users. *Tier 3: demonstrated with a load test, results attached.*
- [ ] PERF-17 The application starts cleanly from an empty container and an existing database, and shuts down gracefully.
- [ ] PERF-18 The health endpoint reports failure when the database is unreachable.
- [ ] PERF-19 Recommended: the backup has been restored into staging and the application works against it.
