import subprocess
import MySQLdb
from django.core.management.base import BaseCommand
from django.conf import settings
import re


class Command(BaseCommand):
    help = "Sync remote MySQL database to local"

    def add_arguments(self, parser):
        parser.add_argument(
            "--remote-host",
            required=True,
            help="SSH target in user@host format (e.g. root@150.136.152.76)",
        )

    def handle(self, *args, **options):
        db = settings.DATABASES["default"]

        remote_host = options["remote_host"]
        name = db["NAME"]
        user = db["USER"]
        password = db["PASSWORD"]
        port = int(db.get("PORT", 3306))
        db_host = db["HOST"]

        if not settings.DEBUG:
            raise Exception("This command should only run in DEBUG mode (local).")

        self.stdout.write(
            self.style.WARNING(
                f'⚠️  This will overwrite all data in local DB "{name}". Continue? [y/N] '
            )
        )
        confirm = input()
        if confirm.lower() != "y":
            self.stdout.write("Aborted.")
            return

        self.stdout.write(f"📦 Dumping remote DB from {remote_host}...")
        dump = subprocess.run(
            [
                "ssh",
                remote_host,
                f"docker exec nq_db mysqldump --add-drop-table --no-tablespaces --single-transaction "
                f"--set-gtid-purged=OFF --skip-comments -h 127.0.0.1 -u {user} -p{password} -P {port} {name}",
            ],
            capture_output=True,
            text=True,
            check=True,
        )

        self.stdout.write("💾 Importing to local DB...")
        connection = MySQLdb.connect(
            host=db_host,
            user=user,
            password=password,
            port=port,
            db=name,
        )
        cursor = connection.cursor()

        cursor.execute("SET FOREIGN_KEY_CHECKS=0;")

        # Drop all tables first
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        for (table,) in tables:
            cursor.execute(f"DROP TABLE IF EXISTS `{table}`;")

        self.stdout.write(f"🗑️  Dropped {len(tables)} existing tables...")

        # Now import
        statements = re.split(r";\s*\n", dump.stdout)
        for statement in statements:
            statement = statement.strip()
            if not statement or re.match(r"^--", statement):
                continue
            try:
                cursor.execute(statement)
            except MySQLdb.Warning:
                pass

        cursor.execute("SET FOREIGN_KEY_CHECKS=1;")

        connection.commit()
        cursor.close()
        connection.close()

        self.stdout.write(self.style.SUCCESS("✅ Sync complete!"))
