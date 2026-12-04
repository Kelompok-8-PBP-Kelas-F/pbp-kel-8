from rest_framework import serializers


class NewsArticleSerializer(serializers.Serializer):
    """Serializer for normalizing NewsAPI article payloads for API clients."""

    title = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()
    content = serializers.SerializerMethodField()
    url = serializers.SerializerMethodField()
    image_url = serializers.SerializerMethodField()
    source_name = serializers.SerializerMethodField()
    author = serializers.SerializerMethodField()
    published_at = serializers.SerializerMethodField()

    def _clean_text(self, value):
        return str(value).strip() if value is not None else ""

    def get_title(self, obj):
        return self._clean_text(obj.get("title"))

    def get_description(self, obj):
        return self._clean_text(obj.get("description"))

    def get_content(self, obj):
        return self._clean_text(obj.get("content"))

    def get_url(self, obj):
        return self._clean_text(obj.get("url"))

    def get_image_url(self, obj):
        return self._clean_text(obj.get("urlToImage"))

    def get_source_name(self, obj):
        source = obj.get("source")
        if isinstance(source, dict):
            return self._clean_text(source.get("name"))
        return self._clean_text(source)

    def get_author(self, obj):
        return self._clean_text(obj.get("author"))

    def get_published_at(self, obj):
        return self._clean_text(obj.get("publishedAt"))
