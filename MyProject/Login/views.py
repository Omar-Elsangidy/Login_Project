from django.shortcuts import render, redirect
from .forms import RegistrationForm
from .models import account, AnalyticsReport
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.views import View
from django.contrib.admin.views.decorators import staff_member_required
from datetime import datetime
import json
from django.core.serializers.json import DjangoJSONEncoder
# Create your views here.

def RegisterPage(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('name')
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            password_check = form.cleaned_data.get('password_check')
            if User.objects.filter(username=username).exists():
                error_message = "Username already taken."
                return render(request, 'Login/registration.html', {'form': form, 'error': error_message})

            if User.objects.filter(email=email).exists():
                error_message = "Email already in use."
                return render(request, 'Login/registration.html', {'form': form, 'error': error_message})
            
            user = User.objects.create_user(username=username, email=email, password=password)
            acc = account(Username=username, Email=email, Password = password)
            acc.save()
            login(request, user)
            return redirect('UserHome')
    else:
        form = RegistrationForm()
    context = {'form' : form }
    return render(request, 'Login/registration.html', context)
    
def LoginPage(request):
        if request.method=="POST":
        # form = LoginForm(request.POST)
        # if form.is_valid():
            username = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            user = authenticate(request, username=username, email=email, password=password)
            if user is not None:
                login(request, user)
                if user.is_superuser or user.is_staff:
                    return redirect('rolechooser') 
                else:
                    return redirect('UserHome')
            else:
                error_message = "User doesnt exist"
            return render(request, 'Login/login.html',{'error' : error_message})
           # if user.status == "admin":
            #    return redirect ('/admin/')
            #elif user.status == "user":
             #   return redirect('UserHome')

    #     form = LoginForm()
    # context = {'form' : form}
        else:
             return render(request, 'Login/login.html')

def logoutPage(request):
    if request.method=="POST":
        logout(request)
        return redirect('login')
    else:
        return redirect('UserHome')
    
@login_required(login_url='login')
def UserHome(request):
    return render(request, 'Login/userhome.html')
        
class ProtectedView(LoginRequiredMixin, View):
    login_url = 'login'
    redirect_field_name = 'next'

    def get(self, request):
        return render(request, 'Login/protected.html')
        
@login_required(login_url='login')
def view_data(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('UserHome')

    reports = AnalyticsReport.objects.all().order_by('Date')

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    selected_column = request.GET.get('column')
    chart_type = request.GET.get('chart_type')

    if start_date and end_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            reports = reports.filter(Date__range=[start, end])
        except ValueError:
            pass  


    labels=[]
    data=[]

    columns = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","R","S","T"]

    chart_types = request.GET.getlist('chart_type')
    
    if selected_column:
        labels = [str(r.Date) for r in reports]
        data = [getattr(r, selected_column, 0) for r in reports]

    context = {
        'reports': reports,
        'start_date': start_date,
        'end_date': end_date,
        'data': json.dumps(data, cls=DjangoJSONEncoder),
        'labels': json.dumps(labels, cls=DjangoJSONEncoder),
        'selected_column': selected_column,
        'chart_types': chart_types,
        'columns': columns,
        
    }
    return render(request, 'Login/view_data.html', context)

@login_required(login_url='login')
def RoleChooser(request):
    if request.user.is_staff or request.user.is_superuser:
        return render(request, 'Login/rolechooser.html')
    else:
        # Regular users skip this and go straight home
        return redirect('UserHome')