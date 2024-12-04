from django.db import migrations
from django.db.models import Max

def populate_last_report_date(apps, schema_editor):
    # Get the models
    Client = apps.get_model('main_site', 'Client')
    Report = apps.get_model('main_site', 'Report')
    
    # Iterate through all clients
    for client in Client.objects.all():
        # Find the latest report date for this client
        latest_report = Report.objects.filter(report_client=client).aggregate(
            latest_date=Max('report_date')
        )
        
        # Update the client's last_report_date
        if latest_report['latest_date']:
            client.last_report_date = latest_report['latest_date']
            client.save()

class Migration(migrations.Migration):
    dependencies = [
        ('main_site', '0035_client_last_report_date'),  # Replace with your actual previous migration
    ]

    operations = [
        migrations.RunPython(populate_last_report_date),
    ]