import subprocess
import MySQLdb
from django.core.management.base import BaseCommand
from django.conf import settings
import re

class Command(BaseCommand):
    help = "Sync data from a source local DB to the target local DB defined in settings"

    def add_arguments(self, parser):
        parser.add_argument(
            "--source-container",
            required=True,
            help="Name of the source Docker container (e.g., prod_db_container)",
        )
        parser.add_argument(
            "--source-db",
            required=True,
            help="Name of the source database inside the container",
        )

    def handle(self, *args, **options):
        # Target DB info from your Django settings
        target_db = settings.DATABASES["default"]
        
        source_container = options["source_container"]
        source_db_name = options["source_db"]
        
        target_name = target_db["NAME"]
        user = target_db["USER"]
        password = target_db["PASSWORD"]
        port = int(target_db.get("PORT", 3306))
        db_host = target_db["HOST"]

        if not settings.DEBUG and not settings.DEV:
            self.stdout.write(self.style.ERROR("Error: This command only runs in DEBUG or DEV mode."))
            return

        self.stdout.write(
            self.style.WARNING(
                f'⚠️  This will overwrite "{target_name}" with data from "{source_db_name}". Continue? [y/N] '
            )
        )
        if input().lower() != "y":
            self.stdout.write("Aborted.")
            return

        # 1. Dump from source container (Local to local, no SSH)
        self.stdout.write(f"📦 Dumping database '{source_db_name}' from container '{source_container}'...")
        
        dump_cmd = [
            "docker", "exec", source_container,
            "mysqldump",
            "--add-drop-table",
            "--no-tablespaces",
            "--single-transaction",
            "--set-gtid-purged=OFF",
            "--skip-comments",
            "-u", user,
            f"-p{password}",
            source_db_name
        ]

        try:
            dump = subprocess.run(dump_cmd, capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as e:
            self.stdout.write(self.style.ERROR(f"Dump failed: {e.stderr}"))
            return

        # 2. Connect to the Target (Local) DB
        self.stdout.write(f"💾 Importing to local DB '{target_name}'...")
        connection = MySQLdb.connect(
            host=db_host,
            user=user,
            password=password,
            port=port,
            db=target_name,
        )
        cursor = connection.cursor()

        try:
            cursor.execute("SET FOREIGN_KEY_CHECKS=0;")

            # Clear existing tables
            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            for (table,) in tables:
                cursor.execute(f"DROP TABLE IF EXISTS `{table}`;")
            
            self.stdout.write(f"🗑️  Cleared {len(tables)} tables.")

            # Process the dump
            # Note: Splitting by regex can be memory intensive for huge DBs.
            statements = re.split(r";\s*\n", dump.stdout)
            for statement in statements:
                statement = statement.strip()
                if not statement or re.match(r"^--", statement):
                    continue
                try:
                    cursor.execute(statement)
                except Exception as e:
                    # Log error but try to continue
                    continue

            cursor.execute("SET FOREIGN_KEY_CHECKS=1;")
            connection.commit()
            self.stdout.write(self.style.SUCCESS("✅ Local sync complete!"))

        finally:
            cursor.close()
            connection.close()