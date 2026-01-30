from django.core.management.base import BaseCommand
from apps.customers.tasks import ingest_data

class Command(BaseCommand):
    help = 'Ingest data from Excel files using Celery task'

    def handle(self, *args, **options):
        self.stdout.write('Triggering ingestion task...')
        ingest_data.delay()
        self.stdout.write(self.style.SUCCESS('Ingestion task triggered successfully'))
