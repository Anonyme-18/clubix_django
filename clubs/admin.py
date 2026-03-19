from django.contrib import admin
from django.utils import timezone

from .models import Club, ClubCategory, Membership


@admin.register(ClubCategory)
class ClubCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon', 'color')


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'status', 'created_by', 'reviewed_by', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('name', 'description')
    readonly_fields = ('created_by', 'reviewed_by', 'created_at', 'reviewed_at')
    actions = ['approve_clubs', 'reject_clubs']

    @admin.action(description='Approuver les clubs selectionnes')
    def approve_clubs(self, request, queryset):
        queryset.update(
            status=Club.STATUS_APPROVED,
            reviewed_by=request.user,
            reviewed_at=timezone.now(),
        )

    @admin.action(description='Rejeter les clubs selectionnes')
    def reject_clubs(self, request, queryset):
        queryset.update(
            status=Club.STATUS_REJECTED,
            reviewed_by=request.user,
            reviewed_at=timezone.now(),
        )

    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data and obj.status in {Club.STATUS_APPROVED, Club.STATUS_REJECTED}:
            obj.reviewed_by = request.user
            obj.reviewed_at = timezone.now()
        super().save_model(request, obj, form, change)


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'club', 'role', 'joined_at')
    list_filter = ('role', 'club')
