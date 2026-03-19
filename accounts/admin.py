from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Clubix', {'fields': ('role', 'student_id', 'bio', 'avatar')}),
    )

    def save_model(self, request, obj, form, change):
        if obj.role == 'school_admin':
            obj.is_staff = True
        super().save_model(request, obj, form, change)
