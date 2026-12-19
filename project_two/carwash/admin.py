from django.contrib import admin

from .models import Service, WashRecord


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "is_active")
    list_filter = ("category", "is_active")
    search_fields = ("name",)
    list_editable = ("price", "is_active")
    ordering = ("category", "name")


@admin.register(WashRecord)
class WashRecordAdmin(admin.ModelAdmin):
    list_display = (
        "washed_at",
        "service",
        "customer_name",
        "quantity",
        "unit_price",
        "total_price_display",
        "payment_status",
    )
    list_filter = ("payment_status", "service__category", "washed_at")
    search_fields = ("customer_name", "service__name", "notes")
    readonly_fields = ("created_by",)
    date_hierarchy = "washed_at"

    @admin.display(description="Total")
    def total_price_display(self, obj):
        return obj.total_price

    def save_model(self, request, obj, form, change):
        if not obj.pk and not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
