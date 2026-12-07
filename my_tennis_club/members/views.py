from django.shortcuts import redirect, render
from django.http import HttpResponse
from django.template import loader
from django.utils import timezone
from .forms import SignupForm
from .models import Member


# Shown on the home page plan cards and the sign-up page.
PLAN_DETAILS = [
  (Member.MembershipType.JUNIOR, "Under 18s, with access to junior coaching."),
  (Member.MembershipType.ADULT, "Full playing membership for ages 18–64."),
  (Member.MembershipType.SENIOR, "Discounted membership for ages 65+."),
  (Member.MembershipType.FAMILY, "Two adults and their children under 18."),
]


def membership_plans():
  return [
    {"value": plan.value, "label": plan.label, "fee": Member.FEES[plan], "who": who,
     "featured": plan == Member.MembershipType.ADULT}
    for plan, who in PLAN_DETAILS
  ]




def main(request):
    newest_member = (Member.objects.exclude(joined_date=None)
                     .order_by('-joined_date').first())
    first_joined = (Member.objects.exclude(joined_date=None)
                    .order_by('joined_date').values_list('joined_date', flat=True).first())
    template = loader.get_template('main.html')
    context = {
        'member_count': Member.objects.count(),
        'newest_member': newest_member,
        'first_year': first_joined.year if first_joined else None,
        'plans': membership_plans(),
    }
    return HttpResponse(template.render(context, request))


def signup(request):
  if request.method == "POST":
    form = SignupForm(request.POST, request.FILES)
    if form.is_valid():
      member = form.save(commit=False)
      member.joined_date = timezone.localdate()
      member.save()
      # Remember who just signed up, so the confirmation page can't be opened for other members.
      request.session["signup_member_id"] = member.pk
      return redirect("signup_done")
  else:
    form = SignupForm(initial={"membership_type": request.GET.get("plan")})
  return render(request, "signup.html", {"form": form, "plans": membership_plans()})


def signup_done(request):
  member = Member.objects.filter(pk=request.session.get("signup_member_id")).first()
  if member is None:
    return redirect("signup")
  return render(request, "signup_done.html", {"member": member})




def members(request):
  mymembers = Member.objects.all().values()
  template = loader.get_template('all_members.html')
  context = {
    'mymembers': mymembers,
  }
  return HttpResponse(template.render(context, request))


def details(request, id):
  mymember = Member.objects.get(id=id)
  template = loader.get_template('details.html')
  context = {
    'mymember': mymember,
  }
  return HttpResponse(template.render(context, request))


def testing(request):
  template = loader.get_template('template.html')
  context = {
    'fruits': ['Apple', 'Banana', 'Cherry'],   
  }
  return HttpResponse(template.render(context, request))


def details1(request,id):
  mymember = Member.objects.get(id=id)
  template = loader.get_template('details1.html')
  context = {
    'mymember': mymember,
  }
  return HttpResponse(template.render(context, request))



"""
def home(request):
    return HttpResponse("Hello world Home!")

"""


"""

def members(request):
    template = loader.get_template('myfirst.html')
    return HttpResponse(template.render())

"""
