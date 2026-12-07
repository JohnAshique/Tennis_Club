from django import forms

from .models import Member


class SignupForm(forms.ModelForm):
  """Public sign-up form. Club-controlled fields (status, expiry, fees paid, coach) are left out."""

  agree_to_pay = forms.BooleanField(
    label="I agree to pay my membership fee using the method I chose above.",
    error_messages={"required": "Please confirm you will pay your membership fee."},
  )

  class Meta:
    model = Member
    fields = [
      "firstname", "lastname", "email", "phone", "date_of_birth", "address", "photo",
      "emergency_contact_name", "emergency_contact_phone",
      "skill_level", "playing_hand", "preferred_play",
      "membership_type", "payment_method",
    ]
    labels = {
      "firstname": "First name",
      "lastname": "Last name",
      "phone": "Phone number",
      "photo": "Profile photo (optional)",
      "emergency_contact_name": "Emergency contact name",
      "emergency_contact_phone": "Emergency contact phone",
      "membership_type": "Membership plan",
      "payment_method": "How will you pay?",
    }
    widgets = {
      "date_of_birth": forms.DateInput(attrs={"type": "date"}),
      "address": forms.Textarea(attrs={"rows": 2}),
      "membership_type": forms.RadioSelect,
      "payment_method": forms.RadioSelect,
    }

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    # The model allows these to be blank (for older records), but a new sign-up must give them.
    for name in ("email", "phone", "membership_type", "payment_method"):
      self.fields[name].required = True
    # Radio buttons shouldn't offer the empty "---------" choice.
    for name in ("membership_type", "payment_method"):
      self.fields[name].choices = [c for c in self.fields[name].choices if c[0]]
    for name, field in self.fields.items():
      if not isinstance(field.widget, (forms.RadioSelect, forms.CheckboxInput, forms.ClearableFileInput)):
        field.widget.attrs.setdefault("class", "form-control")

  def clean_email(self):
    email = self.cleaned_data["email"].strip().lower()
    if Member.objects.filter(email__iexact=email).exists():
      raise forms.ValidationError("A member with this email address is already registered.")
    return email
