from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.modules.users.models import Role
from backend.app.modules.permissions.models import Permission, RolePermission


def main():
    db = SessionLocal()

    created = 0
    skipped = 0

    try:
        role = db.scalar(
            select(Role).where(Role.code == "admin")
        )

        if role is None:
            raise RuntimeError("Системная роль admin не найдена.")

        permissions = db.scalars(
            select(Permission).where(Permission.is_system.is_(True))
        ).all()

        for permission in permissions:
            existing = db.get(
                RolePermission,
                (role.id, permission.id),
            )

            if existing:
                skipped += 1
                continue

            db.add(
                RolePermission(
                    role_id=role.id,
                    permission_id=permission.id,
                )
            )
            created += 1

        db.commit()

        print("\nРазрешения администратора обработаны.")
        print(f"Назначено новых: {created}")
        print(f"Уже было назначено: {skipped}")
        print(f"Всего системных разрешений: {len(permissions)}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
