from django.db import migrations

def migrate_office_name_to_office(apps, schema_editor):
    Client = apps.get_model('main_site', 'Client')
    Office = apps.get_model('main_site', 'Office')

    # Create Office objects for each unique office_name
    office_mapping = {}
    for client in Client.objects.all():
        if client.office_name:
            office_name = client.office_name.strip()
            if office_name not in office_mapping:
                office, created = Office.objects.get_or_create(name=office_name)
                office_mapping[office_name] = office
            else:
                office = office_mapping[office_name]
            
            # Update the client with the new office reference
            client.office = office
            client.save()

class Migration(migrations.Migration):
    dependencies = [
        ('main_site', '0028_alter_internalnote_note_office_client_office'),
    ]

    operations = [
        migrations.RunPython(migrate_office_name_to_office),
    ]
