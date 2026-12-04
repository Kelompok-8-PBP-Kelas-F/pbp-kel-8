import logging

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import NewsAPIError, fetch_fashion_articles, filter_fashion_articles
from .serializers import NewsArticleSerializer

logger = logging.getLogger(__name__)


@api_view(["GET"])
@permission_classes([AllowAny])
def news_list_api(request):
    """Return fashion news articles, optionally filtered by query parameter `q`."""
    query = request.query_params.get("q", "").strip()

    try:
        articles = fetch_fashion_articles()
    except NewsAPIError:
        logger.exception("Unable to load fashion news for API")
        return Response(
            {
                "error": "Berita fashion tidak tersedia saat ini. Silakan coba lagi nanti.",
                "query": query,
                "count": 0,
                "articles": [],
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    filtered_articles = filter_fashion_articles(articles, query)
    serializer = NewsArticleSerializer(filtered_articles, many=True)

    return Response(
        {
            "query": query,
            "count": len(serializer.data),
            "articles": serializer.data,
        },
        status=status.HTTP_200_OK,
    )
