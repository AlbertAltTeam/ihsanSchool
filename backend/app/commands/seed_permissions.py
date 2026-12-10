from sqlalchemy import select

from backend.app.db.session import SessionLocal
from backend.app.modules.permissions.models import Permission


PERMISSIONS = [
    ("users.read", "Просмотр пользователей", "Просмотр учетных записей пользователей"),
    ("users.create", "Создание пользователей", "Создание учетных записей пользователей"),
    ("users.update", "Изменение пользователей", "Изменение учетных записей пользователей"),
    ("users.delete", "Удаление пользователей", "Удаление учетных записей пользователей"),

    ("roles.read", "Просмотр ролей", "Просмотр списка ролей"),
    ("roles.manage", "Управление ролями", "Создание и изменение ролей"),

    ("permissions.read", "Просмотр разрешений", "Просмотр каталога разрешений"),
    ("permissions.manage", "Управление разрешениями", "Назначение разрешений ролям"),

    ("people.read", "Просмотр людей", "Просмотр карточек людей"),
    ("people.create", "Создание людей", "Создание карточек людей"),
    ("people.update", "Изменение людей", "Изменение карточек людей"),

    ("students.read", "Просмотр учеников", "Просмотр учеников"),
    ("students.manage", "Управление учениками", "Создание, изменение и архивирование учеников"),

    ("teachers.read", "Просмотр учителей", "Просмотр учителей"),
    ("teachers.manage", "Управление учителями", "Создание и изменение карточек учителей"),

    ("classes.read", "Просмотр классов", "Просмотр учебных классов"),
    ("classes.manage", "Управление классами", "Создание и изменение учебных классов"),

    ("attendance.read", "Просмотр посещаемости", "Просмотр посещаемости"),
    ("attendance.manage", "Управление посещаемостью", "Отметка и изменение посещаемости"),

    ("grades.read", "Просмотр оценок", "Просмотр оценок и успеваемости"),
    ("grades.manage", "Управление оценками", "Выставление и изменение оценок"),

    ("finance.read", "Просмотр финансов", "Просмотр финансовых данных"),
    ("finance.manage", "Управление финансами", "Управление начислениями и платежами"),

    ("reports.read", "Просмотр отчетов", "Просмотр школьных отчетов"),
    ("settings.manage", "Управление настройками", "Изменение системных настроек"),
]


def main():
    db = SessionLocal()

    created = 0
    skipped = 0

    try:
        for code, name, description in PERMISSIONS:
            existing = db.scalar(
                select(Permission).where(Permission.code == code)
            )

            if existing:
                skipped += 1
                continue

            db.add(
                Permission(
                    code=code,
                    name=name,
                    description=description,
                    is_system=True,
                )
            )
            created += 1

        db.commit()

        print("\nКаталог разрешений обработан.")
        print(f"Создано: {created}")
        print(f"Уже существовало: {skipped}")
        print(f"Всего в каталоге: {len(PERMISSIONS)}")

    except Exception:
        db.rollback()
        print("Ошибка при заполнении каталога разрешений.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
