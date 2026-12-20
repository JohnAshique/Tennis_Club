import re
import shutil
import tempfile
from datetime import date
from io import BytesIO

from django.contrib.auth.models import User
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .models import Member

TEMP_MEDIA = tempfile.mkdtemp()


def make_member(**extra):
  fields = dict(
    firstname="Ada", lastname="Smith",
    email="ada@example.com", address="1 Private Street",
    emergency_contact_name="Bob Smith", emergency_contact_phone="0400 000 000",
    membership_type=Member.MembershipType.ADULT,
    fees_paid=True,
    skill_level=Member.SkillLevel.ADVANCED,
    playing_hand=Member.PlayingHand.LEFT,
    preferred_play=Member.PreferredPlay.DOUBLES,
    coach="Coach Carter",
  )
  fields.update(extra)
  return Member.objects.create(**fields)


class MemberDetailPageTests(TestCase):

  def setUp(self):
    self.client.force_login(User.objects.create_user("viewer"))

  def test_shows_public_fields(self):
    m = make_member()
    html = self.client.get(f"/members/details/{m.id}").content.decode()
    for text in ["Adult", "Advanced", "Left-handed", "Doubles", "Coach Carter"]:
      self.assertIn(text, html)

  def test_hides_private_fields(self):
    m = make_member(phone="0499 999 999", date_of_birth=date(1990, 7, 15))
    html = self.client.get(f"/members/details/{m.id}").content.decode()
    for text in ["ada@example.com", "1 Private Street", "Bob Smith", "0400 000 000", "0499 999 999", "1990"]:
      self.assertNotIn(text, html)

  def test_member_without_new_fields_still_renders(self):
    m = Member.objects.create(firstname="Old", lastname="Member")
    response = self.client.get(f"/members/details/{m.id}")
    self.assertEqual(response.status_code, 200)
    self.assertNotIn("Tennis</h4>", response.content.decode())

  def test_unknown_member_returns_404(self):
    self.assertEqual(self.client.get("/members/details/9999").status_code, 404)

  def test_new_members_default_to_active(self):
    self.assertEqual(make_member().status, Member.Status.ACTIVE)


class HomePagePrivacyTests(TestCase):

  def test_home_page_does_not_link_to_or_name_members(self):
    m = make_member(firstname="Zelda", lastname="Newest", joined_date=timezone.localdate())
    html = self.client.get("/").content.decode()
    self.assertNotIn("Meet our Members", html)
    self.assertNotIn("Newest member", html)
    self.assertNotIn("Zelda", html)
    self.assertNotIn(f"/members/details/{m.id}", html)
    self.assertNotIn('href="/members/"', html)


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class MemberPhotoTests(TestCase):

  @classmethod
  def tearDownClass(cls):
    shutil.rmtree(TEMP_MEDIA, ignore_errors=True)
    super().tearDownClass()

  def test_uploaded_photo_is_shown_and_served(self):
    buf = BytesIO()
    Image.new("RGB", (10, 10), "green").save(buf, "PNG")
    m = make_member(photo=SimpleUploadedFile("ada.png", buf.getvalue(), content_type="image/png"))

    self.client.force_login(User.objects.create_user("viewer"))
    html = self.client.get(f"/members/details/{m.id}").content.decode()
    self.assertIn(m.photo.url, html)
    self.assertEqual(self.client.get("/" + m.photo.url.lstrip("/")).status_code, 200)


PASSWORD = "Backhand-Volley-42"


def signup_data(**extra):
  data = dict(
    firstname="Nova", lastname="Lee", email="nova@example.com", phone="0411 111 111",
    membership_type="junior", payment_method="bank_transfer", agree_to_pay="on",
    password1=PASSWORD, password2=PASSWORD,
  )
  data.update(extra)
  return data


class SignupPageTests(TestCase):

  def test_home_page_has_signup_button_and_fees(self):
    html = self.client.get("/").content.decode()
    self.assertIn('class="btn-signup"', html)
    self.assertIn('href="/signup/"', html)
    self.assertIn(f"${Member.FEES[Member.MembershipType.ADULT]}", html)
    self.assertIn('href="/signup/?plan=family"', html)
    self.assertNotIn("$XX", html)

  def test_signup_page_shows_form_fees_and_payment_options(self):
    html = self.client.get("/signup/").content.decode()
    for text in ["About you", "Membership plan and fees", "Payment", "Bank transfer", "Pay at the clubhouse",
                 f"${Member.FEES[Member.MembershipType.SENIOR]}"]:
      self.assertIn(text, html)
    # Club-controlled fields must not be on the public form
    for name in ["status", "fees_paid", "membership_expiry", "coach"]:
      self.assertNotIn(f'name="{name}"', html)

  def test_plan_link_preselects_plan(self):
    html = self.client.get("/signup/?plan=family").content.decode()
    self.assertRegex(html, r'value="family"[^>]*checked')

  def test_valid_signup_creates_unpaid_member_and_shows_payment_details(self):
    response = self.client.post("/signup/", signup_data(), follow=True)
    m = Member.objects.get(email="nova@example.com")
    self.assertEqual(m.joined_date, timezone.localdate())
    self.assertFalse(m.fees_paid)
    self.assertEqual(m.status, Member.Status.ACTIVE)
    self.assertEqual(m.payment_method, Member.PaymentMethod.BANK_TRANSFER)
    self.assertRedirects(response, "/signup/thanks/")
    html = response.content.decode()
    self.assertIn("Welcome, Nova!", html)
    self.assertIn(f"${Member.FEES[Member.MembershipType.JUNIOR]}", html)
    self.assertIn(m.payment_reference, html)
    self.assertIn("BSB", html)

  def test_missing_required_fields_show_errors(self):
    response = self.client.post("/signup/", {})
    self.assertEqual(response.status_code, 200)
    form = response.context["form"]
    for name in ["firstname", "lastname", "email", "phone", "membership_type", "payment_method", "agree_to_pay",
                 "password1", "password2"]:
      self.assertIn(name, form.errors)
    self.assertEqual(Member.objects.count(), 0)

  def test_duplicate_email_is_rejected(self):
    make_member(email="nova@example.com")
    response = self.client.post("/signup/", signup_data(email="NOVA@example.com"))
    self.assertIn("already registered", response.content.decode())
    self.assertEqual(Member.objects.count(), 1)

  def test_cannot_set_club_fields_from_the_form(self):
    self.client.post("/signup/", signup_data(fees_paid="on", status="expired", coach="Me"))
    m = Member.objects.get(email="nova@example.com")
    self.assertFalse(m.fees_paid)
    self.assertEqual(m.status, Member.Status.ACTIVE)
    self.assertEqual(m.coach, "")

  def test_thanks_page_redirects_without_a_signup(self):
    self.assertRedirects(self.client.get("/signup/thanks/"), "/signup/")


class MemberAdminTests(TestCase):

  def setUp(self):
    self.client.force_login(User.objects.create_superuser("admin", "admin@example.com", "pw"))

  def test_admin_change_page_lists_all_sections(self):
    m = make_member()
    html = self.client.get(f"/admin/members/member/{m.id}/change/").content.decode()
    for section in ["Basic details", "Contact (private)", "Membership", "Tennis"]:
      self.assertIn(section, html)

  def test_admin_list_filters_by_status(self):
    make_member()
    make_member(firstname="Paused", status=Member.Status.PAUSED)
    html = self.client.get("/admin/members/member/?status__exact=paused").content.decode()
    self.assertIn("Paused", html)
    self.assertNotIn(">Ada<", html)


class SignupLoginTests(TestCase):

  def test_signup_creates_login_but_asks_member_to_log_in(self):
    response = self.client.post("/signup/", signup_data(email="Nova@Example.com"), follow=True)
    m = Member.objects.get(email="nova@example.com")
    self.assertIsNotNone(m.user)
    self.assertEqual(m.user.username, "nova@example.com")
    self.assertTrue(m.user.check_password(PASSWORD))
    self.assertFalse(m.user.is_staff)

    # Not logged in yet: the confirmation page points to the login page, and the header still says Log in.
    html = response.content.decode()
    self.assertIn("Your account is ready", html)
    self.assertIn('href="/login/" class="btn-club btn-submit"', html)
    self.assertNotIn('action="/logout/"', html)
    self.assertRedirects(self.client.get("/profile/"), "/login/?next=/profile/")

    response = self.client.post("/login/", {"username": "nova@example.com", "password": PASSWORD}, follow=True)
    self.assertContains(response, "Hi, Nova")

  def test_passwords_must_match(self):
    response = self.client.post("/signup/", signup_data(password2="Something-Else-99"))
    self.assertIn("password2", response.context["form"].errors)
    self.assertFalse(Member.objects.exists())
    self.assertFalse(User.objects.exists())

  def test_weak_password_is_rejected(self):
    response = self.client.post("/signup/", signup_data(password1="12345678", password2="12345678"))
    self.assertIn("password1", response.context["form"].errors)
    self.assertFalse(Member.objects.exists())

  def test_email_already_used_by_a_login_is_rejected(self):
    User.objects.create_user("nova@example.com")
    response = self.client.post("/signup/", signup_data())
    self.assertIn("already registered", response.content.decode())
    self.assertFalse(Member.objects.exists())


class LoginTests(TestCase):

  def setUp(self):
    self.client.post("/signup/", signup_data())

  def test_login_with_email_any_case_goes_to_profile(self):
    response = self.client.post("/login/", {"username": " NOVA@example.com ", "password": PASSWORD})
    self.assertRedirects(response, "/profile/")

  def test_wrong_password_shows_error(self):
    response = self.client.post("/login/", {"username": "nova@example.com", "password": "wrong"})
    self.assertContains(response, "don&#x27;t match")

  def test_logout_logs_out(self):
    self.client.post("/login/", {"username": "nova@example.com", "password": PASSWORD})
    self.assertRedirects(self.client.post("/logout/"), "/")
    self.assertRedirects(self.client.get("/profile/"), "/login/?next=/profile/")

  def test_header_links_change_when_logged_in(self):
    html = self.client.get("/").content.decode()
    self.assertIn('href="/login/"', html)
    self.assertNotIn("MEMBERS", html)
    self.client.post("/login/", {"username": "nova@example.com", "password": PASSWORD})
    html = self.client.get("/").content.decode()
    self.assertIn('href="/profile/" class="nav-user" title="My profile">Nova</a>', html)
    self.assertNotIn(">My profile</a>", html)
    self.assertIn('action="/logout/"', html)
    self.assertIn('href="/members/"', html)


class MembersOnlyPageTests(TestCase):

  def test_members_list_and_details_need_login(self):
    m = make_member()
    self.assertRedirects(self.client.get("/members/"), "/login/?next=/members/")
    self.assertRedirects(self.client.get(f"/members/details/{m.id}"),
                         f"/login/?next=/members/details/{m.id}")

  def test_logged_in_member_can_see_members_list(self):
    make_member(firstname="Listed")
    self.client.force_login(User.objects.create_user("viewer"))
    self.assertContains(self.client.get("/members/"), "Listed")


class ProfileTests(TestCase):

  def test_profile_shows_own_private_details_only(self):
    me = make_member(firstname="Mia", email="mia@example.com", phone="0422 222 222", fees_paid=False)
    make_member(firstname="Other", email="other@example.com", address="9 Secret Road")
    me.user = User.objects.create_user("mia@example.com")
    me.save()
    self.client.force_login(me.user)
    html = self.client.get("/profile/").content.decode()
    for text in ["Hi, Mia", "mia@example.com", "0422 222 222", "1 Private Street", me.payment_reference, "Not paid yet"]:
      self.assertIn(text, html)
    for text in ["other@example.com", "9 Secret Road"]:
      self.assertNotIn(text, html)

  def test_staff_account_without_member_record(self):
    self.client.force_login(User.objects.create_superuser("admin", "admin@example.com", "pw"))
    self.assertContains(self.client.get("/profile/"), "isn't linked to a club member")


class PasswordResetTests(TestCase):

  def test_existing_member_without_login_can_set_first_password(self):
    m = make_member(firstname="Old", email="Old.Member@example.com")
    response = self.client.post("/password-reset/", {"email": "old.member@example.com"})
    self.assertRedirects(response, "/password-reset/sent/")

    m.refresh_from_db()
    self.assertEqual(m.user.username, "old.member@example.com")
    self.assertFalse(m.user.has_usable_password())
    self.assertEqual(len(mail.outbox), 1)
    self.assertEqual(mail.outbox[0].to, ["old.member@example.com"])

    link = re.search(r"http://testserver(/reset/\S+/)", mail.outbox[0].body).group(1)
    form_page = self.client.get(link, follow=True)  # Django swaps the token for a session-held one.
    self.client.post(form_page.redirect_chain[-1][0],
                     {"new_password1": PASSWORD, "new_password2": PASSWORD})
    response = self.client.post("/login/", {"username": "old.member@example.com", "password": PASSWORD})
    self.assertRedirects(response, "/profile/")

  def test_unknown_email_sends_nothing_and_creates_no_account(self):
    response = self.client.post("/password-reset/", {"email": "nobody@example.com"})
    self.assertRedirects(response, "/password-reset/sent/")
    self.assertEqual(len(mail.outbox), 0)
    self.assertFalse(User.objects.exists())

  def test_reset_for_member_who_already_has_login_reuses_it(self):
    self.client.post("/signup/", signup_data())
    self.client.post("/password-reset/", {"email": "nova@example.com"})
    self.assertEqual(User.objects.count(), 1)
    self.assertEqual(len(mail.outbox), 1)


class HeaderNameTests(TestCase):

  def test_header_uses_current_member_first_name(self):
    m = make_member(firstname="Mia", email="mia@example.com")
    m.user = User.objects.create_user("mia@example.com", first_name="Old")
    m.save()
    self.client.force_login(m.user)
    self.assertContains(self.client.get("/"), 'title="My profile">Mia</a>')

  def test_staff_account_shows_username(self):
    self.client.force_login(User.objects.create_superuser("admin", "admin@example.com", "pw"))
    self.assertContains(self.client.get("/"), 'title="My profile">admin</a>')
