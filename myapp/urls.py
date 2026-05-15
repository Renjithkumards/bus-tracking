
from django.contrib import admin
from django.urls import path

from CTplus import views

urlpatterns = [
    path('login_post/',views.login_post),

    ############## Admin ################
    path('AdminHome/',views.AdminHome),
    path('ViewRoute/',views.ViewRoute),
    path('AddRoute/',views.AddRoute),
    path('EditRoute/<id>/',views.EditRoute),
    path('DeleteRoute/<id>/',views.DeleteRoute),
    path('ViewStops/<id>/',views.ViewStops),
    path('AddStop/',views.AddStop),
    path('DeleteStop/<id>/',views.DeleteStop),
    path('VerifyBusOwner/',views.VerifyBusOwner),
    path('AcceptBusOwner/<id>/',views.AcceptBusOwner),
    path('RejectBusOwner/<id>/',views.RejectBusOwner),
    path('VerifyCollege/', views.VerifyCollege),
    path('AcceptCollege/<id>/', views.AcceptCollege),
    path('RejectCollege/<id>/', views.RejectCollege),
    path('AdminViewBuses/<id>/', views.AdminViewBuses),
    path('AdminChangePassword/',views.AdminChangePassword),
    path('AdminViewComplaints/',views.AdminViewComplaints),
    path('ReplyComplaint/<id>/',views.ReplyComplaint),
    path('ViewStRequest/',views.ViewStRequest),
    path('AdminAcceptRequest/<id>/',views.AdminAcceptRequest),
    path('AdminRejectRequest/<id>/',views.AdminRejectRequest),

    ############## Bus Owner ################

    path('BusOwnerRegistration/',views.BusOwnerRegistration),
    path('BusOwnerHome/',views.BusOwnerHome),
    path('ManageBuses/',views.ManageBuses),
    path('AddBus/',views.AddBus),
    path('EditBus/<id>/',views.EditBus),
    path('DeleteBus/<id>/',views.DeleteBus),
    path('ManageSchedule/<id>/',views.ManageSchedule),
    path('AddSchedule/',views.AddSchedule),
    path('DeleteSchedule/<id>/',views.DeleteSchedule),
    path('ManageStops/<id>/',views.ManageStops),
    path('OwnerAddStop/',views.OwnerAddStop),
    path('OwnerDeleteStop/<id>/',views.OwnerDeleteStop),
    path('ManageStaff/',views.ManageStaff),
    path('EditStaff/<id>/',views.EditStaff),
    path('DeleteStaff/<id>/',views.DeleteStaff),
    path('AllocateBus/<id>/',views.AllocateBus),
    path('DeleteAllocatedBus/<id>/',views.DeleteAllocatedBus),

    ############## College ################

    path('CollegeRegistration/',views.CollegeRegistration),
    path('CollegeHome/',views.CollegeHome),
    path('VerifyStudents/',views.VerifyStudents),
    path('AcceptStudent/<id>/',views.AcceptStudent),
    path('RejectStudent/<id>/',views.RejectStudent),
    path('CollegeViewRequest/',views.CollegeViewRequest),
    path('CollegeAcceptRequest/<id>/',views.CollegeAcceptRequest),
    path('CollegeRejectRequest/<id>/',views.CollegeRejectRequest),



    ############## Flutter ################

    path('FlutterLogin/',views.FlutterLogin),

    ############## Staff ################

    path('StaffViewAllocatedBuses/',views.StaffViewAllocatedBuses),
    path('StaffViewBusSchedule/',views.StaffViewBusSchedule),
    path('StaffViewBusStops/',views.StaffViewBusStops),
    path('StaffViewPass/',views.StaffViewPass),
    path('StaffUpdateLocation/',views.StaffUpdateLocation),
    path('StaffViewProfile/',views.StaffViewProfile),

    ############## Student ################

    path('ViewCollages/',views.ViewCollages),
    path('StudentViewStops/',views.StudentViewStops),
    path('StudentRegistreation/',views.StudentRegistreation),
    path('StudentViewBus/',views.StudentViewBus),
    path('StudentSendComplaint/',views.StudentSendComplaint),
    path('StudentViewComplaints/',views.StudentViewComplaints),
    path('StudentViewBusSchedule/',views.StudentViewBusSchedule),
    path('StudentViewBusStops/',views.StudentViewBusStops),
    path('ViewAllRoutes/',views.ViewAllRoutes),
    path('RequestSt/',views.RequestSt),
    path('ViewRequestStatus/',views.ViewRequestStatus),
    path('StudentViewRequestStops/',views.StudentViewRequestStops),
    path('StudentAddStStop/',views.StudentAddStStop),
    path('raz_pay/',views.raz_pay),
    path('ProfileViewFlutter/',views.ProfileViewFlutter),
    path('StudentUpdateProfile/',views.StudentUpdateProfile),

    path('ForgotPassword/', views.ForgotPassword),
    path('forgotpasswordflutter/', views.forgotpasswordflutter),
    path('verifyOtpflutterPost/', views.verifyOtpflutterPost),
    path('changePasswordflutter/', views.changePasswordflutter),
    path('forgotPassword_otp/', views.forgotPassword_otp),
    path('verifyOtp/', views.verifyOtp),
    path('verifyOtpPost/', views.verifyOtpPost),
    path('new_password/', views.new_password),
    path('changePassword/', views.changePassword),
    path('LogOut/', views.LogOut),




]
