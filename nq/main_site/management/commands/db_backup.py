import os
import subprocess
import gzip
import shutil
from datetime import datetime
from django.core.management.base import BaseCommand
from django.conf import settings


class Command(BaseCommand):
    help = "Backup the database with GFS retention (Hourly, Daily, Weekly, Monthly, Yearly)"

    def handle(self, *args, **options):
        db_conf = settings.DATABASES["default"]
        db_name = db_conf["NAME"]
        db_user = db_conf["USER"]
        db_password = db_conf["PASSWORD"]
        db_host = db_conf["HOST"]

        # Define base backup directory
        base_dir = os.path.join(settings.BASE_DIR, "backups", "db")
        now = datetime.now()
        timestamp = now.strftime("%Y-%m-%d-%H%M%S")

        # 1. Setup Directories
        intervals = ["Hourly", "Daily", "Weekly", "Monthly", "Yearly"]
        dirs = {name: os.path.join(base_dir, name) for name in intervals}
        for path in dirs.values():
            os.makedirs(path, exist_ok=True)

        # 2. Run Backup (Hourly)
        hourly_file = os.path.join(dirs["Hourly"], f"{db_name}-{timestamp}.sql.gz")
        self.stdout.write(f"📦 Starting backup: {hourly_file}")

        try:
            # We use a pipe to gzip directly to save disk space during the process
            dump_cmd = [
                "mysqldump",
                f"-h{db_host}",
                f"-u{db_user}",
                f"-p{db_password}",
                "--single-transaction",
                "--quick",
                "--no-tablespaces",  # <--- Add this flag here
                db_name,
            ]

            with gzip.open(hourly_file, "wb") as f:
                subprocess.run(dump_cmd, stdout=f, check=True)

            self.stdout.write(self.style.SUCCESS("✅ Hourly backup created."))

        except subprocess.CalledProcessError as e:
            self.stderr.write(self.style.ERROR(f"❌ Backup failed: {e}"))
            return

        # 3. GFS Logic: Copy to other folders based on date
        self.process_gfs_rotation(hourly_file, now, dirs)

        # 4. Cleanup: Retain only N files per category
        self.retain_files(dirs["Hourly"], 24)
        self.retain_files(dirs["Daily"], 7)
        self.retain_files(dirs["Weekly"], 4)
        self.retain_files(dirs["Monthly"], 12)
        self.retain_files(dirs["Yearly"], 10)

    def process_gfs_rotation(self, source_file, now, dirs):
        filename = os.path.basename(source_file)

        # Daily: Every backup can be a daily candidate, or just the first of the day
        # Here we copy the latest hourly to daily
        shutil.copy2(source_file, os.path.join(dirs["Daily"], filename))

        # Weekly: If it's Monday (0)
        if now.weekday() == 0:
            shutil.copy2(source_file, os.path.join(dirs["Weekly"], filename))

        # Monthly: If it's the 1st of the month
        if now.day == 1:
            shutil.copy2(source_file, os.path.join(dirs["Monthly"], filename))

        # Yearly: If it's Jan 1st
        if now.month == 1 and now.day == 1:
            shutil.copy2(source_file, os.path.join(dirs["Yearly"], filename))

    def retain_files(self, directory, count):
        files = sorted(
            [
                os.path.join(directory, f)
                for f in os.listdir(directory)
                if f.endswith(".gz")
            ],
            key=os.path.getmtime,
        )
        if len(files) > count:
            to_delete = files[:-count]
            for f in to_delete:
                os.remove(f)
                self.stdout.write(
                    self.style.WARNING(f"🗑️ Deleted old backup: {os.path.basename(f)}")
                )
