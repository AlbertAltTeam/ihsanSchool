from getpass import getpass

from sqlalchemy import select

from backend.app.core.security.passwords import hash_password
from backend.app.db.session import SessionLocal
from backend.app.modules.people.models import Person
from backend.app.modules.users.models import Role, User, UserRole


def main():
    print("\nСоздание первого администратора ihsanSchool\n")

    first_name = input("Имя: ").strip()
    last_name = input("Фамилия: ").strip()
    username = input("Логин: ").strip()

    if not first_name or not last_name or not username:
        print("Ошибка: имя, фамилия и логин обязательны.")
        return

    password = getpass("Пароль: ")
    password_repeat = getpass("Повторите пароль: ")

    if len(password) < 12:
        print("Ошибка: пароль должен содержать минимум 12 символов.")
        return

    if password != password_repeat:
        print("Ошибка: пароли не совпадают.")
        return

    db = SessionLocal()

    try:
        existing_user = db.scalar(
            select(User).where(User.username == username)
        )

        if existing_user:
            print("Ошибка: такой логин уже существует.")
            return

        role = db.scalar(
            select(Role).where(Role.code == "admin")
        )

        if role is None:
            role = Role(
                code="admin",
                name="Администратор",
                description="Полный доступ к управлению школой",
                is_system=True,
            )
            db.add(role)
            db.flush()

        person = Person(
            first_name=first_name,
            last_name=last_name,
        )
        db.add(person)
        db.flush()

        user = User(
            person_id=person.id,
            username=username,
            password_hash=hash_password(password),
        )
        db.add(user)
        db.flush()

        db.add(
            UserRole(
                user_id=user.id,
                role_id=role.id,
            )
        )

        db.commit()

        print("\nАдминистратор успешно создан!")
        print(f"Логин: {username}")

    except Exception:
        db.rollback()
        print("Не удалось создать администратора.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    main()
