import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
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

  def test_shows_public_fields(self):
    m = make_member()
    html = self.client.get(f"/members/details/{m.id}").content.decode()
    for text in ["Adult", "Advanced", "Left-handed", "Doubles", "Coach Carter"]:
      self.assertIn(text, html)

  def test_hides_private_fields(self):
    m = make_member()
    html = self.client.get(f"/members/details/{m.id}").content.decode()
    for text in ["ada@example.com", "1 Private Street", "Bob Smith", "0400 000 000"]:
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

    html = self.client.get(f"/members/details/{m.id}").content.decode()
    self.assertIn(m.photo.url, html)
    self.assertEqual(self.client.get("/" + m.photo.url.lstrip("/")).status_code, 200)


def signup_data(**extra):
  data = dict(
    firstname="Nova", lastname="Lee", email="nova@example.com", phone="0411 111 111",
    membership_type="junior", payment_method="bank_transfer", agree_to_pay="on",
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
    for name in ["firstname", "lastname", "email", "phone", "membership_type", "payment_method", "agree_to_pay"]:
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
