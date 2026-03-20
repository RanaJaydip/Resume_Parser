from django.core.management.base import BaseCommand

from core.services.nltk_parser import ensure_nltk_resources


class Command(BaseCommand):
    help = "Download required NLTK corpora/models for resume parsing."

    def handle(self, *args, **options):
        ok = ensure_nltk_resources(raise_on_failure=False)
        if ok:
            self.stdout.write(self.style.SUCCESS("NLTK resources are ready."))
        else:
            self.stdout.write(
                self.style.WARNING(
                    "NLTK downloads may have failed (no internet / restricted environment). "
                    "Resume parsing may return an error until resources are available."
                )
            )
