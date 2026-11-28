
from database.connection import get_connection


def create_group(name: str, description: str | None, owner_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO groups (name, description, owner_id)
                VALUES (%s, %s, %s)
                RETURNING *
                """,
                (name, description, owner_id),
            )
            group = cur.fetchone()

            cur.execute(
                """
                INSERT INTO group_members
                    (group_id, user_id, role, permissions)
                VALUES (%s, %s, 'owner', '{"manage_members": true, "manage_group": true}'::jsonb)
                """,
                (group["id"], owner_id),
            )
        conn.commit()

    return group


def list_my_groups(user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT g.id, g.name, g.description, g.owner_id,
                       g.created_at, gm.role, gm.permissions
                FROM groups g
                JOIN group_members gm ON gm.group_id = g.id
                WHERE gm.user_id = %s
                ORDER BY g.created_at DESC
                """,
                (user_id,),
            )
            return cur.fetchall()
def add_member(group_id: int, user_id: int, role: str = "member"):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM groups WHERE id = %s",
                (group_id,),
            )

            if cur.fetchone() is None:
                return None

            cur.execute(
                """
                INSERT INTO group_members (group_id, user_id, role)
                VALUES (%s, %s, %s)
                ON CONFLICT (group_id, user_id) DO NOTHING
                RETURNING *
                """,
                (group_id, user_id, role),
            )
            member = cur.fetchone()

        conn.commit()

    return member


def get_member_access(group_id: int, user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT role, permissions
                FROM group_members
                WHERE group_id = %s AND user_id = %s
                """,
                (group_id, user_id),
            )
            return cur.fetchone()
