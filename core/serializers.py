from rest_framework import serializers


class ParseResumeSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True)
    text = serializers.CharField(required=False, allow_blank=False)
    resume = serializers.FileField(required=False)

    def validate(self, attrs):
        if not attrs.get("text") and not attrs.get("resume"):
            raise serializers.ValidationError("Provide `text` or upload `resume` file.")
        return attrs


class ScrapeUrlSerializer(serializers.Serializer):
    url = serializers.URLField()

