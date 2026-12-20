from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.contrib.auth.models import User

from .models import Member


def create_login(member, password=None):
  """Create a login account for a member, using their email as the username.

  With no password the account can't be logged into until the member sets one
  through "Forgot password?".
  """
  email = member.email.strip().lower()
  user = User.objects.create_user(
    username=email, email=email, password=password,
    first_name=member.firstname, last_name=member.lastname,
  )
  member.user = user
  return user


class SignupForm(forms.ModelForm):
  """Public sign-up form. Club-controlled fields (status, expiry, fees paid, coach) are left out."""

  password1 = forms.CharField(
    label="Choose a password", strip=False,
    widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    help_text="At least 8 characters, not too common and not only numbers.",
  )
  password2 = forms.CharField(
    label="Confirm password", strip=False,
    widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
  )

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
    if (Member.objects.filter(email__iexact=email).exists()
        or User.objects.filter(username__iexact=email).exists()):
      raise forms.ValidationError("A member with this email address is already registered.")
    return email

  def clean(self):
    cleaned = super().clean()
    password1, password2 = cleaned.get("password1"), cleaned.get("password2")
    if password1 and password2 and password1 != password2:
      self.add_error("password2", "The two passwords don't match.")
    elif password1:
      # Check the password against the site's rules, including "too similar to your name or email".
      candidate = User(username=cleaned.get("email") or "", email=cleaned.get("email") or "",
                       first_name=cleaned.get("firstname") or "", last_name=cleaned.get("lastname") or "")
      try:
        password_validation.validate_password(password1, candidate)
      except forms.ValidationError as error:
        self.add_error("password1", error)
    return cleaned


class MemberLoginForm(AuthenticationForm):
  """Log in with the email address used to sign up."""

  username = forms.CharField(
    label="Email",
    widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email", "class": "form-control"}),
  )

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.fields["password"].widget.attrs["class"] = "form-control"
    self.error_messages["invalid_login"] = (
      "That email and password don't match. Passwords are case-sensitive."
    )

  def clean_username(self):
    # Accounts store the email in lower case. Staff usernames like "admin" are unaffected.
    return self.cleaned_data["username"].strip().lower()


class MemberPasswordResetForm(PasswordResetForm):
  """Password reset that also works for members who signed up before logins existed.

  If the email belongs to a member with no login account yet, one is created
  (without a password) so the reset link lets them choose their first password.
  Unknown emails get no email, and the page looks the same either way.
  """

  def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.fields["email"].widget.attrs["class"] = "form-control"

  def get_users(self, email):
    email = email.strip().lower()
    for member in Member.objects.filter(email__iexact=email).select_related("user"):
      user = member.user
      if user is None:
        if User.objects.filter(username__iexact=email).exists():
          continue  # Another record already uses this email for its login.
        user = create_login(member)
        member.save(update_fields=["user"])
      if user.is_active:
        yield user
