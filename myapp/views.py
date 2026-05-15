import random
from datetime import datetime

import qrcode
from Demos.win32ts_logoff_disconnected import username
from dateutil.relativedelta import relativedelta
from django.contrib import messages
from django.contrib.auth import authenticate, login, update_session_auth_hash, logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.http import JsonResponse
from django.shortcuts import render, redirect

from Qrbasedctcardsystem import settings
from .models import *


# Create your views here.


def login_post(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            if user.groups.filter(name="Admin").exists():
                login(request, user)
                return redirect('/CTplus/AdminHome/')
            elif user.groups.filter(name="Owner").exists():
                ob = owner_table.objects.get(login=user)
                if ob.status == 'Accepted':
                    login(request, user)
                    return redirect('/CTplus/BusOwnerHome/')
                else:
                    messages.warning(request, 'You are not verified yet!!')
                    return redirect('/CTplus/login_post/')
            elif user.groups.filter(name="College").exists():
                ob = college_table.objects.get(login=user)
                if ob.status == 'Accepted':
                    login(request, user)
                    return redirect('/CTplus/CollegeHome/')
                else:
                    messages.warning(request, 'You are not verified yet!!')
            else:
                messages.warning(request, 'Username or Password Incorrect')
                return redirect('/CTplus/login_post/')
        else:
            messages.warning(request, 'Invalid Username or Password')
            return redirect('/CTplus/login_post/')
    return render(request, 'loginindex.html')


############################### Admin ##############################

def AdminHome(request):
    return render(request, 'adminindex.html')


def ViewRoute(request):
    ob = route_table.objects.all()
    return render(request, 'admin/view route.html', {"data": ob})


def AddRoute(request):
    from_route = request.POST['from']
    to_route = request.POST['to']
    details = request.POST['details']
    ob = route_table()
    ob.From = from_route
    ob.To = to_route
    ob.details = details
    ob.save()
    return redirect('/CTplus/ViewRoute/')


def EditRoute(request, id):
    from_route = request.POST['from']
    to_route = request.POST['to']
    details = request.POST['details']
    ob = route_table.objects.get(id=id)
    ob.From = from_route
    ob.To = to_route
    ob.details = details
    ob.save()
    return redirect('/CTplus/ViewRoute/')


def DeleteRoute(request, id):
    route_table.objects.get(id=id).delete()
    return redirect('/CTplus/ViewRoute/')


def ViewStops(request, id):
    ob = stop_table.objects.filter(route__id=id)
    request.session['route_id'] = id
    return render(request, 'admin/View Stop.html', {"data": ob})


def AddStop(request):
    stopname = request.POST['stopname']
    longitude = request.POST['longitude']
    latitude = request.POST['latitude']
    rt = request.session['route_id']
    ob = stop_table()
    ob.stopname = stopname
    ob.longitude = longitude
    ob.latitude = latitude
    ob.route_id = rt
    ob.save()
    return redirect(f'/CTplus/ViewStops/{rt}/')


def DeleteStop(request, id):
    stop_table.objects.get(id=id).delete()
    rt = request.session['route_id']
    return redirect(f'/CTplus/ViewStops/{rt}/')


def VerifyBusOwner(request):
    ob = owner_table.objects.all
    return render(request, 'admin/View_owner.html', {'data': ob})


def AcceptBusOwner(request, id):
    ob = owner_table.objects.get(id=id)
    ob.status = 'Accepted'
    ob.save()
    return redirect('/CTplus/VerifyBusOwner')


def RejectBusOwner(request, id):
    ob = owner_table.objects.get(id=id)
    ob.status = 'Rejected'
    ob.save()
    return redirect('/CTplus/VerifyBusOwner')


def VerifyCollege(request):
    ob = college_table.objects.all
    return render(request, 'admin/verify_college.html', {'data': ob})


def AcceptCollege(request, id):
    ob = college_table.objects.get(id=id)
    ob.status = 'Accepted'
    ob.save()
    return redirect('/CTplus/VerifyCollege')


def RejectCollege(request, id):
    ob = college_table.objects.get(id=id)
    ob.status = 'Rejected'
    ob.save()
    return redirect('/CTplus/VerifyCollege')


def AdminViewBuses(request, id):
    ob = bus_table.objects.filter(owner__id=id)
    return render(request, 'admin/View_Bus.html', {'data': ob})


def AdminViewComplaints(request):
    ob = complaint_table.objects.all()
    return render(request, 'admin/complaint.html', {'data': ob})


def ReplyComplaint(request, id):
    ob = complaint_table.objects.get(id=id)
    ob.replay = request.POST['reply']
    ob.save()
    return redirect('/CTplus/AdminViewComplaints/')


def ViewStRequest(request):
    st = request_buspass.objects.filter(status__in=['Accepted by college', 'Accepted', 'paid'])
    return render(request, 'admin/view pass request.html', {'data': st})


def AdminAcceptRequest(request, id):
    ob = request_buspass.objects.get(id=id)
    ob.status = 'Accepted'
    ob.save()

    # ✅ Generate QR code with bus pass ID
    qr_data = str(ob.id)  # This is what the app will scan

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    qr_path = f"media/BusPassQR/{ob.id}.png"
    img.save(qr_path)

    # Optional: store QR path in DB (add this field if you don’t have it)
    # ob.qr_code = f"BusPassQR/{ob.id}.png"
    # ob.save()


    return redirect('/CTplus/ViewStRequest/')


def AdminRejectRequest(request, id):
    ob = request_buspass.objects.get(id=id)
    ob.status = 'Rejected'
    ob.save()
    return redirect('/CTplus/ViewStRequest/')


def AdminChangePassword(request):
    if request.method == 'POST':
        current_password = request.POST['current_password']
        new_password = request.POST['new_password']
        user = request.user
        if not user.check_password(current_password):
            messages.warning(request, 'Current Password Incorrect')
            return redirect('/CTplus/AdminChangePassword/')
        user.set_password(new_password)
        user.save()
        update_session_auth_hash(request, user)
        messages.success(request, 'Password Changed Succesfully! Log in')
        return redirect('/CTplus/login_post/')
    return render(request, 'admin/change_password.html')


############################### Bus Owner ##############################

def BusOwnerRegistration(request):
    if request.method == 'POST':
        name = request.POST['name']
        phno = request.POST['phno']
        email = request.POST['email']
        place = request.POST['place']
        post = request.POST['post']
        pin = request.POST['pin']
        photo = request.FILES['photo']
        username = request.POST['username']
        password = request.POST['password']
        status = 'pending'
        ob = owner_table()
        ob.name = name
        ob.phno = phno
        ob.email = email
        ob.place = place
        ob.post = post
        ob.pin = pin
        ob.photo = photo
        ob.status = status
        if User.objects.filter(username=username).exists():
            messages.warning(request, 'Username Already Taken')
            return redirect('/CTplus/BusOwnerRegistration/')
        if User.objects.filter(email=email).exists():
            messages.warning(request, 'Email Already exists')
            return redirect('/CTplus/BusOwnerRegistration/')
        user = User.objects.create(username=username, password=make_password(password), email=email, first_name=name,
                                   last_name=name)
        user.save()
        user.groups.add(Group.objects.get(name='Owner'))
        ob.login = user
        ob.save()
        messages.success(request, 'Registered Successfully! Wait to be verified')
        return redirect('/CTplus/login_post/')
    return render(request, 'Bus owner/Registration.html')


def BusOwnerHome(request):
    return render(request, 'BOindex.html')


def ManageBuses(request):
    ob = bus_table.objects.filter(owner__login__id=request.user.id)
    print(ob)
    return render(request, 'Bus owner/Manage_bus.html', {'data': ob})


def AddBus(request):
    name = request.POST['name']
    number = request.POST['number']
    permit = request.FILES['permit']
    photo = request.FILES['photo']
    ob = bus_table()
    ob.owner = owner_table.objects.get(login__id=request.user.id)
    ob.name = name
    ob.number = number
    ob.permit = permit
    ob.photo = photo
    ob.longitude = 0.0
    ob.latitude = 0.0
    ob.status = 'pending'
    ob.save()
    return redirect('/CTplus/ManageBuses/')


def EditBus(request, id):
    name = request.POST['name']
    number = request.POST['number']
    ob = bus_table.objects.get(id=id)
    ob.name = name
    ob.number = number
    if 'permit' in request.FILES:
        permit = request.FILES['permit']
        ob.permit = permit
        ob.save()
    if 'photo' in request.FILES:
        photo = request.FILES['photo']
        ob.photo = photo
        ob.save()
    ob.save()
    return redirect('/CTplus/ManageBuses/')


def DeleteBus(request, id):
    bus_table.objects.get(id=id).delete()
    return redirect('/CTplus/ManageBuses/')


def ManageSchedule(request, id):
    ob = schedule_table.objects.filter(bus__id=id)
    request.session['busid'] = id
    route = route_table.objects.all()
    return render(request, 'Bus owner/bus_schedule.html', {'data': ob, 'route': route})


def AddSchedule(request):
    route = request.POST['route']
    time = request.POST['time']
    s = request.session['busid']
    ob = schedule_table()
    ob.bus_id = s
    ob.route_id = route
    ob.time = time
    ob.save()
    return redirect(f'/CTplus/ManageSchedule/{s}')


def DeleteSchedule(request, id):
    s = request.session['busid']
    schedule_table.objects.filter(id=id).delete()
    return redirect(f'/CTplus/ManageSchedule/{s}/')


def ManageStops(request, id):
    dd = schedule_table.objects.get(id=id)
    ob = schedule_details_table.objects.filter(schedule__id=id)
    request.session['schedule_id'] = id
    stop = stop_table.objects.filter(route__id=dd.route.id)
    return render(request, 'Bus owner/stop_details.html', {'data': ob, 'stop': stop})


def OwnerAddStop(request):
    stop = request.POST['stop']
    time = request.POST['time']
    st = request.session['schedule_id']
    ob = schedule_details_table()
    ob.stop_id = stop
    ob.time = time
    ob.schedule_id = st
    ob.save()
    return redirect(f'/CTplus/ManageStops/{st}/')


def OwnerDeleteStop(request, id):
    st = request.session['schedule_id']
    schedule_details_table.objects.get(id=id).delete()
    return redirect(f'/CTplus/ManageStops/{st}/')


def ManageStaff(request):
    if request.method == 'POST':
        name = request.POST['name']
        phone = request.POST['phone']
        email = request.POST['email']
        place = request.POST['place']
        post = request.POST['post']
        pin = request.POST['pin']
        photo = request.FILES['photo']
        licence = request.FILES['licence']
        username = request.POST['username']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return redirect('/CTplus/ManageStaff/')
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already taken')
            return redirect('/CTplus/ManageStaff/')
        user = User.objects.create(username=username, password=make_password(password), email=email, first_name=name)
        user.save()
        user.groups.add(Group.objects.get(name='Staff'))
        ob = driver_table()
        ob.owner = owner_table.objects.get(login__id=request.user.id)
        ob.name = name
        ob.phno = phone
        ob.email = email
        ob.place = place
        ob.post = post
        ob.pin = pin
        ob.photo = photo
        ob.licence = licence
        ob.login = user
        ob.save()
        return redirect('/CTplus/ManageStaff/')
    ob = driver_table.objects.filter(owner__login__id=request.user.id)
    return render(request, 'Bus owner/manage_staff.html', {'data': ob})


def EditStaff(request, id):
    name = request.POST['name']
    phone = request.POST['phone']
    email = request.POST['email']
    place = request.POST['place']
    post = request.POST['post']
    pin = request.POST['pin']
    ob = driver_table.objects.get(id=id)
    ob.name = name
    ob.phno = phone
    ob.email = email
    ob.place = place
    ob.post = post
    ob.pin = pin
    if 'photo' in request.FILES:
        photo = request.FILES['photo']
        ob.photo = photo
        ob.save()
    if 'licence' in request.FILES:
        licence = request.FILES['licence']
        ob.licence = licence
        ob.save()
    ob.save()
    return redirect('/CTplus/ManageStaff/')


def DeleteStaff(request, id):
    driver_table.objects.get(id=id).delete()
    return redirect('/CTplus/ManageStaff/')


def AllocateBus(request, id):
    request.session['driver_id'] = id
    if request.method == 'POST':
        bus = request.POST['bus']
        ob = driver_schedule_table()
        ob.bus_id = bus
        ob.driver_id = id
        ob.date = datetime.today()
        ob.status = 'Assigned'
        ob.save()
        return redirect(f'/CTplus/AllocateBus/{id}/')
    ob = driver_schedule_table.objects.filter(driver_id=id)
    allocations = driver_schedule_table.objects.filter(driver_id=id).select_related('bus')
    allocated_bus_ids = driver_schedule_table.objects.values_list('bus_id', flat=True).distinct()
    buses = bus_table.objects.filter(owner__login__id=request.user.id).exclude(id__in=allocated_bus_ids)
    return render(request, 'Bus owner/allocate_bus.html', {'data': ob, 'buses': buses})


def DeleteAllocatedBus(request, id):
    did = request.session['driver_id']
    driver_schedule_table.objects.get(id=id).delete()
    return redirect(f'/CTplus/AllocateBus/{did}/')


############################### College  ##############################

def CollegeRegistration(request):
    if request.method == 'POST':
        name = request.POST['name']
        place = request.POST['place']
        post = request.POST['post']
        pin = request.POST['pin']
        image = request.FILES['image']
        phno = request.POST['phno']
        licence = request.FILES['licence']
        status = 'pending'
        email = request.POST['email']
        website = request.POST['website']
        username = request.POST['username']
        password = request.POST['password']
        if User.objects.filter(username=username).exists():
            messages.warning(request, 'Username Already Taken')
            return redirect('/CTplus/CollegeRegistration/')
        if User.objects.filter(email=email).exists():
            messages.warning(request, 'Email Already Exists')
            return redirect('/CTplus/CollegeRegistration/')
        user = User.objects.create(username=username, password=make_password(password), email=email, first_name=name,
                                   last_name=name)
        user.save()
        user.groups.add(Group.objects.get(name='College'))
        ob = college_table()
        ob.name = name
        ob.phno = phno
        ob.email = email
        ob.place = place
        ob.post = post
        ob.pin = pin
        ob.image = image
        ob.licence = licence
        ob.status = status
        ob.login = user
        ob.website = website
        ob.save()
        messages.success(request, 'Registered Successfully! Wait to be verified')
        return redirect('/CTplus/login_post/')
    return render(request, 'College/Registration.html')


def CollegeHome(request):
    return render(request, 'clgindex.html')


def VerifyStudents(request):
    ob = student_table.objects.filter(college__login__id=request.user.id)
    return render(request, 'College/verify_students.html', {'data': ob})


def AcceptStudent(request, id):
    ob = student_table.objects.get(id=id)
    ob.status = 'Accepted'
    ob.save()
    return redirect('/CTplus/VerifyStudents/')


def RejectStudent(request, id):
    ob = student_table.objects.get(id=id)
    ob.status = 'Rejected'
    ob.save()
    return redirect('/CTplus/VerifyStudents/')


def CollegeViewRequest(request):
    ob = request_buspass.objects.filter(student__college__login__id=request.user.id)
    return render(request, 'College/view_request.html', {'data': ob})


def CollegeAcceptRequest(request, id):
    ob = request_buspass.objects.get(id=id)
    ob.status = 'Accepted by college'
    ob.save()
    return redirect('/CTplus/CollegeViewRequest/')


def CollegeRejectRequest(request, id):
    ob = request_buspass.objects.get(id=id)
    ob.status = 'Rejected'
    ob.save()
    return redirect('/CTplus/CollegeViewRequest/')


############################### Flutter  ##############################

def FlutterLogin(request):
    username = request.POST['username']
    password = request.POST['password']
    user = authenticate(username=username, password=password)
    if user is not None:
        if user.groups.filter(name='Staff').exists():
            login(request, user)
            return JsonResponse({'status': 'staff', 'lid': user.id, 'name': user.username})
        elif user.groups.filter(name='Student').exists():
            ob = student_table.objects.get(login=user)
            if ob.status == 'Accepted':
                login(request, user)
                return JsonResponse({'status': 'student', 'lid': user.id, 'name': user.username})
            else:
                return JsonResponse({'status': 'pending'})
        else:
            return JsonResponse({'status': 'fail'})
    else:
        return JsonResponse({'status': 'fail'})


############################### Staff  ##############################

def StaffViewAllocatedBuses(request):
    lid = request.POST['lid']
    ob = driver_schedule_table.objects.filter(driver__login__id=lid)
    mdata = []
    for i in ob:
        data = {
            'bid': i.bus.id,
            'bus': i.bus.name,
            'number': i.bus.number,
            'photo': i.bus.photo.url,
            'permit': i.bus.permit.url,
            'date': i.date,
        }
        mdata.append(data)
    print(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StaffViewBusSchedule(request):
    bid = request.POST['bid']
    print(bid)
    ob = schedule_table.objects.filter(bus__id=bid)
    mdata = []
    for i in ob:
        data = {
            'sid': i.id,
            'photo': i.bus.photo.url,
            'route_from': i.route.From,
            'route_to': i.route.To,
            'time': str(i.time),
        }
        mdata.append(data)
    print(mdata)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StaffViewBusStops(request):
    sid = request.POST['sid']
    ob = schedule_details_table.objects.filter(schedule__id=sid)
    mdata = []
    for i in ob:
        data = {
            'stop': i.stop.stopname,
            'time': str(i.time),
        }
        mdata.append(data)
    print(mdata)
    return JsonResponse({'status': 'ok', 'data': mdata})


from django.http import JsonResponse


def StaffViewPass(request):
    try:
        buspass_id = request.POST.get('buspassid')
        ob = request_buspass.objects.get(id=buspass_id)
        routes = pass_route_table.objects.filter(request=ob)

        stop_list = []
        for r in routes:
            stop_list.append({
                'from': r.From.stopname,
                'to': r.to.stopname,
                'rate': r.rate
            })

        data = {
            'task': 'buspass',
            'student': ob.student.name,
            'photo': ob.student.photo.url,
            'route': f"{ob.Route.From} → {ob.Route.To}",
            'issuedate': str(ob.date),
            'expdate': str(ob.expdate),
            'amount': ob.amount,
            'stops': stop_list
        }

        return JsonResponse(data)

    except request_buspass.DoesNotExist:
        return JsonResponse({'task': 'invalid'})
    except Exception as e:
        return JsonResponse({'task': 'error', 'message': str(e)})


def StaffUpdateLocation(request):
    lid = request.POST['lid']
    longitude = request.POST['longitude']
    latitude = request.POST['latitude']
    schedules = driver_schedule_table.objects.filter(driver__login__id=lid)
    for schedule in schedules:
        bus = schedule.bus
        bus.longitude = longitude
        bus.latitude = latitude
        bus.save()
    return JsonResponse({'status': 'ok'})


def StaffViewProfile(request):
    lid = request.POST['lid']
    ob = driver_table.objects.get(login__id=lid)
    data = {
        'name': ob.name,
        'place': ob.place,
        'email': ob.email,
        'phone': str(ob.phno),
        'photo': ob.photo.url,
        'bus_owner_name': ob.owner.name,
    }
    return JsonResponse({'status': 'ok', 'data': data})


############################### Student  ##############################
def ViewCollages(request):
    ob = college_table.objects.all()
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'name': i.name,
            'place': i.place,
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentViewStops(request):
    ob = stop_table.objects.all()
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'stop': i.stopname,
            'latitude': i.latitude,
            'longitude': i.longitude,
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentRegistreation(request):
    name = request.POST['name']
    email = request.POST['email']
    place = request.POST['place']
    pin = request.POST['pin']
    post = request.POST['post']
    phno = request.POST['phone']
    idcard = request.FILES['idcard']
    photo = request.FILES['photo']
    college = request.POST['college']
    username = request.POST['username']
    password = request.POST['password']
    if User.objects.filter(username=username).exists():
        return JsonResponse({'status': 'username'})
    if User.objects.filter(email=email).exists():
        return JsonResponse({'status': 'email'})
    user = User.objects.create(username=username, password=make_password(password), email=email, first_name=name,
                               last_name=name)
    user.save()
    user.groups.add(Group.objects.get(name='Student'))
    ob = student_table()
    ob.name = name
    ob.email = email
    ob.place = place
    ob.post = post
    ob.pin = pin
    ob.phno = phno
    ob.idcard = idcard
    ob.photo = photo
    ob.college_id = college
    ob.status = 'pending'
    ob.login = user
    ob.save()
    return JsonResponse({'status': 'ok'})


def StudentViewBus(request):
    ob = bus_table.objects.all()
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'name': i.name,
            'photo': i.photo.url,
            'number': i.number,
            'longitude': i.longitude,
            'latitude': i.latitude,
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentSendComplaint(request):
    lid = request.POST['lid']
    complaint = request.POST['complaint']
    bus = request.POST['bus']
    ob = complaint_table()
    ob.student = student_table.objects.get(login__id=lid)
    ob.complaint = complaint
    ob.bus_id = bus
    ob.date = datetime.today()
    ob.save()
    return JsonResponse({'status': 'ok'})


def StudentViewComplaints(request):
    lid = request.POST['lid']
    ob = complaint_table.objects.filter(student__login__id=lid)
    mdata = []
    for i in ob:
        data = {
            'complaint': i.complaint,
            'reply': i.replay,
            'date': str(i.date),
            'bus': i.bus.name + ' (' + i.bus.number + ')',
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentViewBusSchedule(request):
    ob = schedule_table.objects.all()
    mdata = []
    for i in ob:
        data = {
            'photo': i.bus.photo.url,
            'bid': i.bus.id,
            'bus': i.bus.name,
            'route': i.route.From + ' To ' + i.route.To,
            'rid': i.route.id,
            'time': str(i.time),
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentViewBusStops(request):
    bid = request.POST['bid']
    rid = request.POST['rid']
    print(bid)
    ob = schedule_details_table.objects.filter(schedule__bus__id=bid, schedule__route__id=rid)
    mdata = []
    for i in ob:
        data = {
            'stop': i.stop.stopname,
            'time': str(i.time),
        }
        mdata.append(data)
    print(mdata)
    return JsonResponse({'status': 'ok', 'data': mdata})


def ViewAllRoutes(request):
    ob = route_table.objects.all()
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'route': i.From + ' To ' + i.To,
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def RequestSt(request):
    lid = request.POST['lid']
    route = request.POST['route']
    ob = request_buspass()
    ob.student = student_table.objects.get(login__id=lid)
    ob.Route_id = route
    ob.date = datetime.today()
    ob.status = 'pending'
    ob.expdate = datetime.today() + relativedelta(months=6)
    ob.amount = 100
    ob.save()
    return JsonResponse({'status': 'ok'})


def ViewRequestStatus(request):
    lid = request.POST['lid']
    ob = request_buspass.objects.filter(student__login__id=lid)
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'route': i.Route.From + ' To ' + i.Route.To,
            'expdate': str(i.expdate),
            'amount': str(i.amount),
            'status': i.status,
            'date': str(i.date),
        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentViewRequestStops(request):
    rid = request.POST['rid']
    ob = pass_route_table.objects.filter(request__id=rid)
    mdata = []
    for i in ob:
        data = {
            'id': i.id,
            'from': i.From.stopname,
            'to': i.to.stopname

        }
        mdata.append(data)
    return JsonResponse({'status': 'ok', 'data': mdata})


def StudentAddStStop(request):
    rid = request.POST['rid']
    from_ = request.POST['from']
    amount = request.POST['amount']
    to = request.POST['to']
    ob = pass_route_table()
    ob.From_id = from_
    ob.to_id = to
    ob.rate = amount
    ob.request_id = rid
    ob.save()
    cb = request_buspass.objects.get(id=rid)
    cb.status = 'Stop Added'
    cb.save()
    return JsonResponse({'status': 'ok'})


def raz_pay(request):
    amount = request.POST['amount']
    rid = request.POST['rid']
    import razorpay
    razorpay_api_key = "rzp_test_MJOAVy77oMVaYv"
    razorpay_secret_key = "MvUZ03MPzLq3lkvMneYECQsk"

    razorpay_client = razorpay.Client(auth=(razorpay_api_key, razorpay_secret_key))

    # amount = 200
    amount = float(amount) * 100

    # Create a Razorpay order (you need to implement this based on your logic)
    order_data = {
        'amount': amount,
        'currency': 'INR',
        'receipt': 'order_rcptid_11',
        'payment_capture': '1',  # Auto-capture payment
    }

    # Create an order
    order = razorpay_client.order.create(data=order_data)

    context = {
        'razorpay_api_key': razorpay_api_key,
        'amount': order_data['amount'],
        'currency': order_data['currency'],
        'order_id': order['id'],
    }

    obj = request_buspass.objects.get(id=rid)
    obj.status = 'paid'
    obj.save()

    return JsonResponse({"status": "ok",
                         'razorpay_api_key': razorpay_api_key,
                         'amount': order_data['amount'],
                         'currency': order_data['currency'],
                         'order_id': order['id'],
                         "id": rid})


def ProfileViewFlutter(request):
    lid = request.POST['lid']
    ob = student_table.objects.get(login__id=lid)
    data = {
        'college': ob.college.name,
        'name': ob.name,
        'place': ob.place,
        'post': ob.post,
        'pin': ob.pin,
        'phno': ob.phno,
        'email': ob.email,
        'photo': ob.photo.url,
        'idcard': ob.idcard.url,
    }
    return JsonResponse({'status': 'ok', 'data': data})


def StudentUpdateProfile(request):
    lid = request.POST['lid']
    name = request.POST['name']
    email = request.POST['email']
    place = request.POST['place']
    pin = request.POST['pin']
    post = request.POST['post']
    phno = request.POST['phone']
    ob = student_table.objects.get(login__id=lid)
    ob.name = name
    ob.email = email
    ob.place = place
    ob.post = post
    ob.pin = pin
    ob.phno = phno
    if 'photo' in request.FILES:
        photo = request.FILES['photo']
        ob.photo = photo
        ob.save()
    if 'idcard' in request.FILES:
        idcard = request.FILES['idcard']
        ob.idcard = idcard
        ob.save()
    ob.save()
    return JsonResponse({'status': 'ok'})


#######################forgotpassword###########################
def ForgotPassword(request):
    return render(request, 'forgot_password.html')


def forgotPassword_otp(request):
    email = request.POST['email']
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        messages.warning(request, 'Email doesnt match')
        return redirect('/CTplus/login_page/')
    otp = random.randint(100000, 999999)
    request.session['otp'] = str(otp)
    request.session['email'] = email

    send_mail('Your Verification Code',
              f'Your verification code is {otp}',
              settings.EMAIL_HOST_USER,
              [email],
              fail_silently=False)
    messages.success(request, 'OTP sent To your Mail')
    return redirect('/CTplus/verifyOtp/')


def verifyOtp(request):
    return render(request, 'otpverification.html')


def verifyOtpPost(request):
    entered_otp = request.POST['entered_otp']
    if request.session.get('otp') == entered_otp:
        messages.success(request, 'otp verified')
        return redirect('/CTplus/new_password/')
    else:
        messages.warning(request, 'Invalid OTP!!')
        return redirect('/CTplus/login_page/')


def new_password(request):
    return render(request, 'new_password.html')


def changePassword(request):
    newpassword = request.POST['newPassword']
    confirmPassword = request.POST['confirmPassword']
    if newpassword == confirmPassword:
        email = request.session.get('email')
        user = User.objects.get(email=email)
        user.set_password(confirmPassword)
        user.save()
        messages.success(request, 'Password Updated Successfully')
        return redirect('/CTplus/login_post/')
    else:
        messages.warning(request, 'The password doesnt match!!')
        return redirect('/CTplus/new_password/')


def forgotpasswordflutter(request):
    email = request.POST['email']
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Email not found'})

    otp = random.randint(100000, 999999)
    PasswordResetOTP.objects.create(email=email, otp=otp)

    send_mail('Your Verification Code',
              f'Your verification code is {otp}',
              settings.EMAIL_HOST_USER,
              [email],
              fail_silently=False)
    return JsonResponse({'status': 'ok', 'message': 'OTP sent'})


def verifyOtpflutterPost(request):
    email = request.POST['email']
    entered_otp = request.POST['entered_otp']
    otp_obj = PasswordResetOTP.objects.filter(email=email).latest('created_at')
    if otp_obj.otp == entered_otp:
        return JsonResponse({'status': 'ok'})
    else:
        return JsonResponse({'status': 'error'})


def changePasswordflutter(request):
    email = request.POST['email']
    newpassword = request.POST['newPassword']
    confirmPassword = request.POST['confirmPassword']
    if newpassword == confirmPassword:
        try:
            user = User.objects.get(email=email)
            user.set_password(confirmPassword)
            user.save()
            return JsonResponse({'status': 'ok'})
        except User.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'User not found'})
    else:
        return JsonResponse({'status': 'error', 'message': 'Passwords do not match'})


def LogOut(requset):
    logout(requset)
    return redirect('/CTplus/login_post/')










