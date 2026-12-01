import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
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

  def test_new_members_default_to_active(self):
    self.assertEqual(make_member().status, Member.Status.ACTIVE)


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
