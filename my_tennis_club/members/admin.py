from django.contrib import admin
from .models import Member


class MemberAdmin(admin.ModelAdmin):
  list_display = ("firstname", "lastname", "membership_type", "status", "membership_expiry", "fees_paid", "payment_method", "skill_level",)
  list_filter = ("status", "membership_type", "fees_paid", "payment_method", "skill_level", "playing_hand", "preferred_play",)
  search_fields = ("firstname", "lastname", "email", "phone",)

  fieldsets = (
    ("Basic details", {
      "fields": ("firstname", "lastname", "date_of_birth", "phone", "joined_date", "photo"),
    }),
    ("Contact (private)", {
      "fields": ("email", "address", "emergency_contact_name", "emergency_contact_phone"),
    }),
    ("Membership", {
      "fields": ("membership_type", "status", "membership_expiry", "fees_paid", "payment_method"),
    }),
    ("Tennis", {
      "fields": ("skill_level", "playing_hand", "preferred_play", "coach"),
    }),
  )

admin.site.register(Member, MemberAdmin)
