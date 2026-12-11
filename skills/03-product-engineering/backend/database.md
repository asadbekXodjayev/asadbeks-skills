# Database schema design

Contents: 1 Process · 2 Cross-cutting columns · 3 RLS · 4 Migrations (expand-contract) · 5 Soft delete traps · 6 Pitfalls · 7 Tools

## 1. Process
1. Requirements -> entities (junction tables for many-to-many).
2. Relationships with cardinality (`User 1--* Project`, `Task *--* Label` via `TaskLabel`).
3. Cross-cutting columns (section 2).
4. Indexes: every foreign key; composite for common filters (`WHERE org_id=? AND status=?`); partial for active rows.
5. Migration plus types (Drizzle, Prisma, TypeORM, Alembic). Full worked schema: `database-examples.md`.
6. ERD in Mermaid (`erDiagram`); from Prisma: `npx prisma-erd-generator` or `npx @dbml/cli prisma2dbml -i schema.prisma | npx dbml-to-mermaid`.

## 2. Cross-cutting columns
Multi-tenancy `organization_id` on tenant tables · `created_at`/`updated_at` everywhere, `created_by`/`updated_by` where audited · `deleted_at TIMESTAMPTZ` for soft delete · `version INTEGER` for optimistic locking · UUID/CUID primary keys (never email or slug) · audit log with before/after JSON for regulated domains.

## 3. Row-level security (Postgres)
```sql
ALTER TABLE tasks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tasks_org_isolation ON tasks FOR ALL TO app_user
  USING (project_id IN (SELECT p.id FROM projects p
         JOIN organization_members om ON om.organization_id = p.organization_id
         WHERE om.user_id = current_setting('app.current_user_id')::text));
-- Filters that must always apply must be RESTRICTIVE
CREATE POLICY tasks_no_deleted ON tasks AS RESTRICTIVE FOR SELECT TO app_user USING (deleted_at IS NULL);
-- per request: SELECT set_config('app.current_user_id', $1, true);
```
Permissive policies for the same command OR together, so a second plain SELECT policy WIDENS access. Use `AS RESTRICTIVE` for always-on filters, or merge the condition into the isolation policy. Test RLS with a non-superuser role; superusers bypass it.

## 4. Migrations: expand then contract
Never reshape a live column in one step.
1. Expand: add the new nullable column or table.
2. Dual-write from application code.
3. Backfill in bounded batches (loop `UPDATE ... WHERE id IN (SELECT id ... LIMIT 5000)` until 0 rows), never one locking update.
4. Switch reads after verifying the backfill.
5. Contract in a later migration: `SET NOT NULL`, drop the old column.
Adding `NOT NULL` to an existing table needs a default or this plan.

## 5. Soft delete traps
- Right-to-erasure (GDPR): a `deleted_at` row still holds personal data; use a real `DELETE` or irreversible anonymization.
- Unique constraints collide with deleted rows: `CREATE UNIQUE INDEX users_email_active_uq ON users (email) WHERE deleted_at IS NULL;`
- `WHERE deleted_at IS NULL` without an index is a full scan.

## 6. Pitfalls
No optimistic locking (concurrent updates overwrite) · missing composite index · mutable keys as primary key · RLS not tested · app-level tenant filtering only (prefer RLS so the database enforces it).
