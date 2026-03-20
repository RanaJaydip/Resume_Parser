from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from core.models import Resume
from core.serializers import ParseResumeSerializer, ScrapeUrlSerializer
from core.services.nltk_parser import (
    ensure_nltk_resources,
    extract_keywords,
    parse_resume_text,
)
from core.services.scraper import scrape_url


class ParseResumeView(APIView):
    """
    POST /api/parse-resume/

    Body:
      - JSON: { "title": "...", "text": "resume text..." }
      - OR multipart form-data: { "title": "...", "resume": <file> }
        (text files work best for the internship demo)
    """

    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def post(self, request):
        serializer = ParseResumeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        validated = serializer.validated_data
        title = validated.get("title", "") or ""
        text = validated.get("text")

        resume_file = validated.get("resume")
        if resume_file is not None and text is None:
            # Best-effort decoding for demo purposes.
            raw_bytes = resume_file.read()
            text = raw_bytes.decode("utf-8", errors="ignore")

        if not text:
            return Response(
                {"error": "Resume text is empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not ensure_nltk_resources(raise_on_failure=False):
            return Response(
                {
                    "error": "NLTK resources are missing. Run `python manage.py setup_nltk`.",
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        parsed = parse_resume_text(text)
        if "error" in parsed:
            return Response(parsed, status=status.HTTP_400_BAD_REQUEST)

        obj = Resume.objects.create(title=title, raw_text=text, parsed_data=parsed)
        return Response(
            {"id": obj.id, "parsed_data": parsed},
            status=status.HTTP_201_CREATED,
        )


class ScrapeUrlView(APIView):
    """
    POST /api/scrape/
    Body: { "url": "https://..." }
    """

    def post(self, request):
        serializer = ScrapeUrlSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        url = serializer.validated_data["url"]

        scraped = scrape_url(url)

        keywords = []
        if ensure_nltk_resources(raise_on_failure=False):
            keywords = extract_keywords(scraped["extracted_text"], top_n=20)

        return Response(
            {
                "url": url,
                "extracted_text": scraped["extracted_text"],
                "keywords": keywords,
            }
        )
