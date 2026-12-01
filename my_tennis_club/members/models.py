from django.db import models


class Member(models.Model):

  class MembershipType(models.TextChoices):
    JUNIOR = "junior", "Junior"
    ADULT = "adult", "Adult"
    SENIOR = "senior", "Senior"
    FAMILY = "family", "Family"

  class Status(models.TextChoices):
    ACTIVE = "active", "Active"
    PAUSED = "paused", "Paused"
    EXPIRED = "expired", "Expired"

  class SkillLevel(models.TextChoices):
    BEGINNER = "beginner", "Beginner"
    INTERMEDIATE = "intermediate", "Intermediate"
    ADVANCED = "advanced", "Advanced"

  class PlayingHand(models.TextChoices):
    RIGHT = "right", "Right-handed"
    LEFT = "left", "Left-handed"

  class PreferredPlay(models.TextChoices):
    SINGLES = "singles", "Singles"
    DOUBLES = "doubles", "Doubles"
    BOTH = "both", "Singles and doubles"

  # Basic details
  firstname = models.CharField(max_length=255)
  lastname = models.CharField(max_length=255)
  phone = models.CharField(max_length=20, null=True, blank=True)
  joined_date = models.DateField(null=True)
  date_of_birth = models.DateField(null=True, blank=True)
  photo = models.ImageField(upload_to="member_photos/", null=True, blank=True)

  # Contact (admin only)
  email = models.EmailField(blank=True)
  address = models.TextField(blank=True)
  emergency_contact_name = models.CharField(max_length=255, blank=True)
  emergency_contact_phone = models.CharField(max_length=20, blank=True)

  # Membership
  membership_type = models.CharField(max_length=10, choices=MembershipType.choices, blank=True)
  status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
  membership_expiry = models.DateField(null=True, blank=True)
  fees_paid = models.BooleanField(default=False)

  # Tennis
  skill_level = models.CharField(max_length=12, choices=SkillLevel.choices, blank=True)
  playing_hand = models.CharField(max_length=5, choices=PlayingHand.choices, blank=True)
  preferred_play = models.CharField(max_length=7, choices=PreferredPlay.choices, blank=True)
  coach = models.CharField("coach assigned", max_length=255, blank=True)

  def __str__(self):
    return f"{self.firstname} {self.lastname}"
