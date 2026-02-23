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
    # Check if the request is a POST method (user submitting the registration form)
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        # Validate the form data based on the RegistrationForm definitions
        if form.is_valid():
            username = form.cleaned_data.get('name')
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            password_check = form.cleaned_data.get('password_check')

            # Check if the username already exists in the database to prevent duplicates
            if User.objects.filter(username=username).exists():
                error_message = "Username already taken."
                return render(request, 'Login/registration.html', {'form': form, 'error': error_message})
            # Check if the email is already registered
            if User.objects.filter(email=email).exists():
                error_message = "Email already in use."
                return render(request, 'Login/registration.html', {'form': form, 'error': error_message})
            # Create the standard Django auth User instance
            user = User.objects.create_user(username=username, email=email, password=password)
            # Create the custom 'account' model instance alongside the auth User
            acc = account(Username=username, Email=email, Password = password)
            acc.save()
            # Automatically log the user in after successful registration and redirect them
            login(request, user)
            return redirect('UserHome')
    else:
        # If it's a GET request, instantiate an empty form for the user to fill out
        form = RegistrationForm()
    # Pass the form (either empty or containing validation errors) to the template
    context = {'form' : form }
    return render(request, 'Login/registration.html', context)
    
def LoginPage(request):
        # Check if the user is submitting login credentials
        if request.method=="POST":
            username = request.POST.get('name')
            email = request.POST.get('email')
            password = request.POST.get('password')
            # Attempt to verify the user with the provided credentials
            user = authenticate(request, username=username, email=email, password=password)
            if user is not None:
                # If authentication is successful, establish a session (log them in)
                login(request, user)

                # Route superusers or staff to a specific role chooser view
                if user.is_superuser or user.is_staff:
                    return redirect('rolechooser') 
                # Route standard users directly to the home page
                else:
                    return redirect('UserHome')
            else:
                # Authentication failed; set an error message
                error_message = "User doesnt exist"
            return render(request, 'Login/login.html',{'error' : error_message})
        else:
             # If it's a GET request, display the blank login page
             return render(request, 'Login/login.html')

def logoutPage(request):
    # Enforce logout only via POST requests (a standard security best practice)
    if request.method=="POST":
        logout(request)
        return redirect('login')
    else:
        # If accessed via GET, just bounce them back to the user home
        return redirect('UserHome')
    # Decorator ensuring only logged-in users can access this view; unauthorized users are sent to 'login'
@login_required(login_url='login')
def UserHome(request):
    return render(request, 'Login/userhome.html')
# Class-based view that mimics the behavior of the @login_required decorator        
class ProtectedView(LoginRequiredMixin, View):
    login_url = 'login'
    # Appends '?next=/current/path/' to the login URL so Django knows where to redirect after login
    redirect_field_name = 'next'

    def get(self, request):
        # Render the protected page for authorized users
        return render(request, 'Login/protected.html')
        
@login_required(login_url='login')
def view_data(request):
    # Hardcode an extra permission layer: restrict access to staff and superusers only
    if not (request.user.is_staff or request.user.is_superuser):
        return redirect('UserHome')
# Fetch all analytics reports from the database and sort them chronologically
    reports = AnalyticsReport.objects.all().order_by('Date')
# Retrieve filtering parameters from the URL query string (e.g., ?start_date=...)
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    selected_column = request.GET.get('column')
    chart_type = request.GET.get('chart_type')
# If the user provided both a start and end date, filter the report query
    if start_date and end_date:
        try:
            # Convert the string dates from the frontend into datetime.date objects
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            # Filter the queryset to only include records inside the specified date range
            reports = reports.filter(Date__range=[start, end])
        except ValueError:
            # Silently ignore the filter if the dates are in an invalid format
            pass  

    # Initialize empty lists for the frontend chart visualization
    labels=[]
    data=[]
    # A predefined list of columns available for data visualization
    columns = ["A","B","C","D","E","F","G","H","I","J","K","L","M","N","O","P","R","S","T"]
    # Get a list of all selected chart types (handles checkboxes or multi-select dropdowns)
    chart_types = request.GET.getlist('chart_type')
    
    # If the user selected a specific column to graph, populate the labels and data arrays
    if selected_column:
        labels = [str(r.Date) for r in reports]
        # Use getattr to dynamically fetch the attribute matching the column name; default to 0 if missing
        data = [getattr(r, selected_column, 0) for r in reports]
    # Package everything into a context dictionary to pass to the HTML template
    context = {
        'reports': reports,
        'start_date': start_date,
        'end_date': end_date,
        # Serialize the lists into JSON strings so frontend JavaScript charting libraries can read them
        'data': json.dumps(data, cls=DjangoJSONEncoder),
        'labels': json.dumps(labels, cls=DjangoJSONEncoder),
        'selected_column': selected_column,
        'chart_types': chart_types,
        'columns': columns,
        
    }
    return render(request, 'Login/view_data.html', context)

@login_required(login_url='login')
def RoleChooser(request):
    # Check if the logged-in user has elevated privileges
    if request.user.is_staff or request.user.is_superuser:
        return render(request, 'Login/rolechooser.html')
    else:
        # Regular users skip this and go straight home
        return redirect('UserHome')