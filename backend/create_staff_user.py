"""Create an agent or admin account from the local backend shell."""

import argparse
import getpass

from app.auth import hash_password
from app.database import create_user, init_db


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--role", choices=("agent", "admin"), required=True)
    args = parser.parse_args()
    password = getpass.getpass("Password: ")
    if len(password) < 8:
        parser.error("Password must contain at least 8 characters")
    init_db()
    user = create_user(args.email.lower(), hash_password(password), args.role)
    print(f"Created {user['role']} account {user['email']} ({user['user_id']})")


if __name__ == "__main__":
    main()
