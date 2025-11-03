from django.shortcuts import render, redirect,get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from .models import Task
from .models import Task, Notification # Import your new Notification model
from django.urls import reverse
from django.http import HttpResponseRedirect

def landing(request):
    return render(request,'login.html')
def register(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        messages.success(request, "Registration successful. Please log in.")
        return redirect('login')

    return render(request, 'register.html')

def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user:
            auth_login(request, user)
            messages.success(request, f"Welcome {user.username}!")

            if user.is_superuser:
                return redirect('task_list')  # Admin: see all tasks
            else:
                return redirect('userland', user_id=user.id)
        else:
            messages.error(request, "Invalid credentials")
            return redirect('login')

    return render(request, 'login.html')


def logout_view(request):
    auth_logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')



    

def get_task_stats(tasks_queryset):
    """Helper function to calculate stats."""
    
    # Calculate all three counts from the base queryset
    all_tasks_count = tasks_queryset.count()
    completed_tasks_count = tasks_queryset.filter(status='completed').count()
    pending_tasks_count = tasks_queryset.filter(status='pending').count() # <-- This is the new part
    
    # Calculate percentage
    completion_percent = int((completed_tasks_count / all_tasks_count) * 100) if all_tasks_count > 0 else 0
    
    return {
        
        'total_count': all_tasks_count,
        'completed_count': completed_tasks_count,
        'completion_percent': completion_percent,
        
       
        'all_tasks_count': all_tasks_count,
        'pending_tasks_count': pending_tasks_count,
        'completed_tasks_count': completed_tasks_count
    }
@login_required
def task_list(request):
    """View for 'All' tasks."""
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)

    tasks = Task.objects.all()
    stats = get_task_stats(tasks) 
    

    all_users = User.objects.filter(is_superuser=False) 
    unread_notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    unread_count = unread_notifications.count()
    # ---------------

    context = {
        'tasks': tasks.order_by('-created_at'),
        'filter': 'all',
        **stats,
        'all_users': all_users,
        'unread_notifications': unread_notifications,
        'unread_count': unread_count  # <-- AND ADD THIS
    }
    return render(request, 'task_list.html', context)

@login_required
def task_list_pending(request):
    """View for 'Pending' tasks."""
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)

    tasks = Task.objects.all() # Base for stats
    stats = get_task_stats(tasks) # Get stats for ALL tasks
    all_users = User.objects.filter(is_superuser=False)
    
    pending_tasks = tasks.filter(status='pending').order_by('-created_at')

    context = {
        'tasks': pending_tasks,
        'filter': 'pending',
        'all_users': all_users,
        **stats
    }
    return render(request, 'task_list.html', context)

@login_required
def task_list_completed(request):
    """View for 'Completed' tasks."""
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)

    tasks = Task.objects.all() # Base for stats
    stats = get_task_stats(tasks) # Get stats for ALL tasks
    all_users = User.objects.filter(is_superuser=False)
    completed_tasks = tasks.filter(status='completed').order_by('-created_at')

    context = {
        'tasks': completed_tasks,
        'filter': 'completed',
        'all_users': all_users,
        **stats
    }
    return render(request, 'task_list.html', context)


@login_required
def task_create(request):
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)
        
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        user_assign_id = request.POST.get('user_assign') 

        if not title:
            messages.error(request, "Title is required.")
            return redirect('task_list')

        # Logic for "All Users"
        if user_assign_id == 'all':
            users_to_assign = User.objects.filter(is_superuser=False)
            task_count = 0
            for user in users_to_assign:
                Task.objects.create(
                    user=user,
                    created_by=request.user,
                    title=title,
                    description=description
                )
                task_count += 1
            messages.success(request, f"Task '{title}' assigned to all {task_count} users.")
        
        # Logic for a specific user
        else:
            try:
                user = User.objects.get(id=user_assign_id)
                Task.objects.create(
                    user=user,
                    created_by=request.user,
                    title=title,
                    description=description
                )
                messages.success(request, f"Task '{title}' assigned to {user.username}.")
            except User.DoesNotExist:
                messages.error(request, "Selected user not found.")
        
    return redirect('task_list')
@login_required
def task_edit(request, pk):
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)

    # Admin can edit any task
    task = get_object_or_404(Task, pk=pk)
    
    if request.method == 'POST':
        task.title = request.POST['title']
        task.description = request.POST.get('description')
        task.status = request.POST.get('status')
        task.save()
        return redirect('task_list')
        
    return render(request, 'edit_task.html', {'task': task}) 

@login_required
def task_delete(request, pk):
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)
        
    task = get_object_or_404(Task, pk=pk)
    task.delete()
    return redirect('task_list')

@login_required
def task_toggle(request, pk):
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)
        
    task = get_object_or_404(Task, pk=pk)
    task.status = 'completed' if task.status == 'pending' else 'pending'
    task.save()
    return redirect(request.META.get('HTTP_REFERER', 'task_list')) 


def get_user_task_stats(user):
    """Helper function to calculate stats for a specific user."""
    tasks_queryset = user.tasks.all() # Get tasks for THIS user
    
    all_tasks_count = tasks_queryset.count()
    completed_tasks_count = tasks_queryset.filter(status='completed').count()
    pending_tasks_count = tasks_queryset.filter(status='pending').count()
    
    completion_percent = int((completed_tasks_count / all_tasks_count) * 100) if all_tasks_count > 0 else 0
    
    return {
        # Footer stats
        'total_count': all_tasks_count,
        'completed_count': completed_tasks_count,
        'completion_percent': completion_percent,
        
        # Filter button counts
        'all_tasks_count': all_tasks_count,
        'pending_tasks_count': pending_tasks_count,
        'completed_tasks_count': completed_tasks_count,
    }


@login_required
def userland(request, user_id):
    """View for a user's 'All' tasks."""
    if request.user.id != user_id and not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('login')

    profile_user = get_object_or_404(User, id=user_id)
    tasks = profile_user.tasks.all().order_by('-created_at')
    stats = get_user_task_stats(profile_user) # Get stats for this user

    context = {
        'profile_user': profile_user,
        'tasks': tasks,
        'filter': 'all',
        **stats  # Add all the count variables
    }
    return render(request, 'userland.html', context)


@login_required
def user_tasks_pending(request, user_id):
    if request.user.id != user_id and not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('login')

    profile_user = get_object_or_404(User, id=user_id)
    tasks = profile_user.tasks.filter(status='pending').order_by('-created_at')
    stats = get_user_task_stats(profile_user)

    context = {
        'profile_user': profile_user,
        'tasks': tasks,
        'filter': 'pending',
        **stats
    }
    return render(request, 'userland.html', context)


@login_required
def user_tasks_completed(request, user_id):
    if request.user.id != user_id and not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('login')

    profile_user = get_object_or_404(User, id=user_id)
    tasks = profile_user.tasks.filter(status='completed').order_by('-created_at')
    stats = get_user_task_stats(profile_user)

    context = {
        'profile_user': profile_user,
        'tasks': tasks,
        'filter': 'completed',
        **stats
    }
    return render(request, 'userland.html', context)



@login_required
def user_task_toggle(request, pk):
    #  Check if the viewer is an Admin
    if not request.user.is_superuser:
        messages.error(request, "Access denied!")
        return redirect('userland', user_id=request.user.id)
        
    # Get and toggle the task
    task = get_object_or_404(Task, pk=pk)
    task.status = 'completed' if task.status == 'pending' else 'pending'
    task.save()
    
    
    referer_url = request.META.get('HTTP_REFERER')
    if referer_url:
        return redirect(referer_url)
    if task.user:
        return redirect('userland', user_id=task.user.id)
    
    
    return redirect('task_list')

    


@login_required
def complete_task_and_notify_admin(request, task_id):
    """
    View for a user to mark their own task as complete.
    This notifies the admin (task creator) who assigned it.
    """
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        if task.user != request.user:
            messages.error(request, "You are not authorized to modify this task.")
            return redirect(reverse('userland', args=[request.user.id]))

        # Update the task status
        task.status = 'completed'
        task.save()

        if task.created_by:
            admin_user = task.created_by  # The admin who created the task
            notification_message = f"Task '{task.title}' assigned to {request.user.username} has been marked as completed."
            
            Notification.objects.create(
                user=admin_user,             # The notification is FOR the admin
                task=task,
                message=notification_message
            )

        messages.success(request, f"Task '{task.title}' marked as completed!")
        
        # Redirect back to the user's task list
        return redirect(reverse('userland', args=[request.user.id]))
    else:
        # If GET request, just redirect
        return redirect(reverse('userland', args=[request.user.id]))
    




@login_required
def mark_notification_as_read(request, notification_id):
    """
    Marks a single notification as read and redirects the user.
    """
    # Get the notification, ensuring it belongs to the logged-in user
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    
    if not notification.is_read:
        notification.is_read = True
        notification.save()
        
    # Redirect back to the task list
    return redirect('task_list')

@login_required
def mark_all_notifications_as_read(request):
    """
    Marks all unread notifications for the logged-in user as read.
    """
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return redirect('task_list')