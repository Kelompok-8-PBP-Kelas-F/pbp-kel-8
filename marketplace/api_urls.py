from django.urls import path

from . import api_views

app_name = "marketplace_api"

urlpatterns = [
    path("items/", api_views.marketplace_items_list_create, name="item_list_create"),
    path("items/<uuid:item_id>/", api_views.marketplace_item_detail, name="item_detail"),
    path("categories/", api_views.marketplace_categories, name="category_list"),
    path("wishlist/", api_views.marketplace_wishlist, name="wishlist_list_create"),
    path(
        "wishlist/<uuid:item_id>/",
        api_views.marketplace_wishlist_delete,
        name="wishlist_delete",
    ),
    path(
        "wishlist/toggle/<uuid:item_id>/",
        api_views.marketplace_wishlist_toggle,
        name="wishlist_toggle",
    ),
    path("seller/items/", api_views.marketplace_seller_items, name="seller_item_list_create"),
    path(
        "seller/items/<uuid:item_id>/",
        api_views.marketplace_seller_item_detail,
        name="seller_item_detail",
    ),
]
