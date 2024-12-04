from django.db import migrations
from django.db.models import F

def populate_client_height(apps, schema_editor):
    # Get the models
    Client = apps.get_model('main_site', 'Client')
    ClientHeight = apps.get_model('main_site', 'ClientHeight')
    
    # Iterate through all clients
    for client in Client.objects.all():
        # Find the latest height entry for this client
        # Order by id descending and take the first entry
        latest_height_entry = ClientHeight.objects.filter(client=client).order_by('-id').first()
        
        # Update the client's height if a latest entry exists
        if latest_height_entry:
            client.height = latest_height_entry.height
            client.save()

class Migration(migrations.Migration):
    dependencies = [
        ('main_site', '0037_client_height'),
    ]

    operations = [
        migrations.RunPython(populate_client_height),
    ]