import os
import subprocess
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

        # Define base backup directory - Ensure this matches your volume mount
        base_dir = os.path.join(settings.BASE_DIR, "backup", "db")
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

        # Use environment variables for the password to hide it from the process list
        env = os.environ.copy()
        env["MYSQL_PWD"] = db_password

        try:
            # shell=True allows the pipe '|' which is faster and results in smaller files
            # --skip-ssl handles MariaDB 11+ connection strictness
            cmd = (
                f"mysqldump -h {db_host} -u {db_user} "
                f"--single-transaction --quick --no-tablespaces --skip-ssl {db_name} "
                f"| gzip -6 > {hourly_file}"
            )

            subprocess.run(cmd, shell=True, check=True, env=env)
            self.stdout.write(self.style.SUCCESS("✅ Hourly backup created."))

        except subprocess.CalledProcessError as e:
            self.stderr.write(self.style.ERROR(f"❌ Backup failed: {e}"))
            return

        # 3. GFS Logic: Copy to other folders based on timing
        self.process_gfs_rotation(hourly_file, now, dirs)

        # 4. Cleanup: Retain only N files per category
        self.retain_files(dirs["Hourly"], 24)  # Last 24 hours
        self.retain_files(dirs["Daily"], 7)  # Last 7 days
        self.retain_files(dirs["Weekly"], 4)  # Last 4 weeks
        self.retain_files(dirs["Monthly"], 12)  # Last 12 months
        self.retain_files(dirs["Yearly"], 10)  # Last 10 years

    def process_gfs_rotation(self, source_file, now, dirs):
        """
        Promotes an hourly backup to Daily/Weekly/Monthly/Yearly tiers
        based on whether a backup for that period already exists.
        This approach is resilient to missed runs and works regardless
        of what time the cron fires.
        """
        filename = os.path.basename(source_file)

        # Daily: promote if no backup exists for today yet
        if not self._has_backup_for(dirs["Daily"], now.strftime("%Y-%m-%d")):
            shutil.copy2(source_file, os.path.join(dirs["Daily"], filename))
            self.stdout.write(f"📅 Promoted to Daily.")

            # Weekly: promote if no backup exists for this year+week yet
            week_key = now.strftime("%Y-W%W")
            if not self._has_backup_for(dirs["Weekly"], week_key):
                shutil.copy2(source_file, os.path.join(dirs["Weekly"], filename))
                self.stdout.write(f"🗓️ Promoted to Weekly.")

            # Monthly: promote if no backup exists for this year+month yet
            month_key = now.strftime("%Y-%m")
            if not self._has_backup_for(dirs["Monthly"], month_key):
                shutil.copy2(source_file, os.path.join(dirs["Monthly"], filename))
                self.stdout.write(f"📆 Promoted to Monthly.")

                # Yearly: promote if no backup exists for this year yet
                year_key = now.strftime("%Y")
                if not self._has_backup_for(dirs["Yearly"], year_key):
                    shutil.copy2(source_file, os.path.join(dirs["Yearly"], filename))
                    self.stdout.write(f"🎆 Promoted to Yearly.")

    def _has_backup_for(self, directory, date_prefix):
        """Check if any .gz file in the directory contains the given date prefix."""
        return any(date_prefix in f for f in os.listdir(directory) if f.endswith(".gz"))

    def retain_files(self, directory, count):
        """Sorts files by modification time and removes the oldest ones."""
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
                try:
                    os.remove(f)
                    self.stdout.write(
                        self.style.WARNING(
                            f"🗑️ Deleted old backup: {os.path.basename(f)}"
                        )
                    )
                except OSError as e:
                    self.stderr.write(self.style.ERROR(f"Error deleting {f}: {e}"))
