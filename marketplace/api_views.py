from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Category, Item, Wishlist
from .serializers import (
    CategorySerializer,
    ItemSerializer,
    WishlistSerializer,
)


def _item_queryset(request):
    items = Item.objects.filter(is_available=True).select_related(
        "seller",
        "category",
    )

    query = request.query_params.get("q", "").strip()
    category_id = request.query_params.get("category", "").strip()
    condition = request.query_params.get("condition", "").strip()
    sort = request.query_params.get("sort", "-created_at").strip()

    if query:
        items = items.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(seller__username__icontains=query)
            | Q(category__name__icontains=query)
        )
    if category_id:
        try:
            category_pk = int(category_id)
        except (ValueError, AttributeError):
            return Item.objects.none()
        items = items.filter(category_id=category_pk)
    if condition:
        items = items.filter(condition=condition)

    allowed_sorts = {
        "newest": "-created_at",
        "oldest": "created_at",
        "price_asc": "price",
        "price_desc": "-price",
    }
    order = allowed_sorts.get(sort, "-created_at")
    return items.order_by(order)


@api_view(["GET"])
@permission_classes([AllowAny])
def marketplace_categories(request):
    categories = Category.objects.all().order_by("name")
    serializer = CategorySerializer(categories, many=True)
    return Response({"count": categories.count(), "categories": serializer.data})


@api_view(["GET"])
@permission_classes([AllowAny])
def marketplace_items_list_create(request):
    if request.method != "GET":
        return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)

    items = _item_queryset(request)
    try:
        page_size = max(1, min(int(request.query_params.get("page_size", 20)), 100))
    except (TypeError, ValueError):
        page_size = 20
    page_number = request.query_params.get("page", 1)
    paginator = Paginator(items, page_size)
    page_obj = paginator.get_page(page_number)

    serializer = ItemSerializer(
        page_obj.object_list,
        many=True,
        context={"request": request},
    )
    return Response(
        {
            "items": serializer.data,
            "count": paginator.count,
            "num_pages": paginator.num_pages,
            "page": page_obj.number,
            "page_size": page_size,
            "has_next": page_obj.has_next(),
            "has_prev": page_obj.has_previous(),
        },
        status=status.HTTP_200_OK,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def marketplace_item_detail(request, item_id):
    item = get_object_or_404(
        Item.objects.select_related("seller", "category"),
        pk=item_id,
    )
    serializer = ItemSerializer(item, context={"request": request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def marketplace_wishlist(request):
    if request.method == "GET":
        entries = (
            Wishlist.objects.filter(user=request.user)
            .select_related("item", "item__seller", "item__category")
            .order_by("-created_at")
        )
        serializer = WishlistSerializer(
            entries,
            many=True,
            context={"request": request},
        )
        return Response(
            {"count": entries.count(), "items": serializer.data},
            status=status.HTTP_200_OK,
        )

    item_id = request.data.get("item") or request.data.get("item_id")
    if not item_id:
        return Response(
            {"error": "item atau item_id wajib diisi."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    item = get_object_or_404(Item, pk=item_id)
    entry, created = Wishlist.objects.get_or_create(user=request.user, item=item)
    serializer = WishlistSerializer(entry, context={"request": request})
    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
    )


@api_view(["DELETE"])
@permission_classes([IsAuthenticated])
def marketplace_wishlist_delete(request, item_id):
    entry = get_object_or_404(Wishlist, user=request.user, item_id=item_id)
    entry.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def marketplace_wishlist_toggle(request, item_id):
    item = get_object_or_404(Item, pk=item_id)
    entry = Wishlist.objects.filter(user=request.user, item=item).first()
    if entry:
        entry.delete()
        wishlisted = False
    else:
        Wishlist.objects.create(user=request.user, item=item)
        wishlisted = True
    return Response({"wishlisted": wishlisted}, status=status.HTTP_200_OK)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def marketplace_seller_items(request):
    if request.method == "GET":
        items = Item.objects.filter(seller=request.user).select_related(
            "seller",
            "category",
        ).order_by("-created_at")
        serializer = ItemSerializer(
            items,
            many=True,
            context={"request": request},
        )
        return Response(
            {"count": items.count(), "items": serializer.data},
            status=status.HTTP_200_OK,
        )

    serializer = ItemSerializer(
        data=request.data,
        context={"request": request},
    )
    if not serializer.is_valid():
        return Response(
            {"error": "Data barang tidak valid.", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )
    item = serializer.save(seller=request.user)
    return Response(
        ItemSerializer(item, context={"request": request}).data,
        status=status.HTTP_201_CREATED,
    )


@api_view(["GET", "PATCH", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def marketplace_seller_item_detail(request, item_id):
    item = get_object_or_404(
        Item.objects.select_related("seller", "category"),
        pk=item_id,
        seller=request.user,
    )

    if request.method == "GET":
        return Response(
            ItemSerializer(item, context={"request": request}).data,
            status=status.HTTP_200_OK,
        )

    if request.method == "DELETE":
        item.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = ItemSerializer(
        item,
        data=request.data,
        partial=request.method == "PATCH",
        context={"request": request},
    )
    if not serializer.is_valid():
        return Response(
            {"error": "Data barang tidak valid.", "errors": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )
    updated_item = serializer.save()
    return Response(
        ItemSerializer(updated_item, context={"request": request}).data,
        status=status.HTTP_200_OK,
    )
