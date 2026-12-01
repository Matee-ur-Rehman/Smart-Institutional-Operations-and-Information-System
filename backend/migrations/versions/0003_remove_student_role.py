"""Remove the student role: only admin, teacher and parent accounts exist.

Project requirement change: students are records only (no login, no console).
- Student accounts (users with role 'student') are removed together with their notifications and device tokens;
  the student records themselves stay (students.user_id is set to NULL).
- Announcements and events addressed to 'students' are changed to 'parents' (the students' families).
- The CHECK constraints are rebuilt without 'student'/'students'.

Revision ID: 0003_remove_student_role
Revises: 0002_m2_operations
"""
from alembic import op

revision = "0003_remove_student_role"
down_revision = "0002_m2_operations"
branch_labels = None
depends_on = None

STUDENT_USERS = "(SELECT id FROM users WHERE role = 'student')"


def _swap_check(table: str, column: str, values: list[str]) -> None:
    name = f"ck_{table}_{column}"
    quoted = ", ".join(f"'{v}'" for v in values)
    with op.batch_alter_table(table) as batch:
        batch.drop_constraint(name, type_="check")
        batch.create_check_constraint(name, f"{column} IN ({quoted})")


def upgrade() -> None:
    op.execute(f"UPDATE announcements SET audience = 'parents' WHERE audience = 'students'")
    op.execute(f"UPDATE events SET audience = 'parents' WHERE audience = 'students'")
    op.execute(f"DELETE FROM notifications WHERE user_id IN {STUDENT_USERS}")
    op.execute(f"DELETE FROM device_tokens WHERE user_id IN {STUDENT_USERS}")
    op.execute(f"UPDATE students SET user_id = NULL WHERE user_id IN {STUDENT_USERS}")
    op.execute("DELETE FROM users WHERE role = 'student'")
    _swap_check("users", "role", ["admin", "teacher", "parent"])
    _swap_check("announcements", "audience", ["all", "teachers", "parents", "class"])
    _swap_check("events", "audience", ["all", "teachers", "parents", "class"])


def downgrade() -> None:
    _swap_check("users", "role", ["admin", "teacher", "student", "parent"])
    _swap_check("announcements", "audience", ["all", "teachers", "students", "parents", "class"])
    _swap_check("events", "audience", ["all", "teachers", "students", "parents", "class"])
