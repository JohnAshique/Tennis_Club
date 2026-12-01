from django.shortcuts import render
from django.http import HttpResponse
from django.template import loader
from .models import Member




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
    }
    return HttpResponse(template.render(context, request))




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
