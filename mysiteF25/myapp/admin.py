from django.contrib import admin
from .models import Publisher, Book, Member, Order


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("username", "first_name", "last_name", "status", "city", "province", "auto_renew")
    list_filter = ("status", "province", "auto_renew")
    search_fields = ("username", "first_name", "last_name", "city")
    fieldsets = (
        (None, {
            "fields": (
                "username", "password", "first_name", "last_name", "status",
                "address", "city", "province", "last_renewal", "auto_renew", "borrowed_books"
            )
        }),
    )


admin.site.register(Publisher)
class BookAdmin(admin.ModelAdmin):
    # field layout in the form
    fields = [
        ("title", "category", "publisher"),
        ("pages", "price", "num_reviews"),
    ]

    # columns in the change list
    list_display = ("title", "category", "price")
class OrderAdmin(admin.ModelAdmin):
    # field layout in the form
    fields = [
        "books",
        ("member", "order_type", "order_date"),
    ]

    # columns in the change list
    list_display = ("id", "member", "order_type", "order_date", "total_items")

admin.site.register(Book, BookAdmin)
admin.site.register(Order, OrderAdmin)