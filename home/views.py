from django.shortcuts import render,redirect,get_list_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile,Document,ActivityLog
import random
from django.shortcuts import get_object_or_404
def home(request):
    return render(request,"home.html")
def register(request):
    if request.method == 'POST':
        username=request.POST.get('username')
        email=request.POST.get('email')
        phone = request.POST.get('phone')
        aadhaar = request.POST.get('aadhaar_number')
        password1=request.POST.get('password1')
        password2=request.POST.get('password2')
        if(password1 != password2):
            messages.info(request,'Passwords do not match')
            return redirect("register")
        if User.objects.filter(username=username).exists():
            messages.info(request,"Username already exists")
            return redirect("home")
        if UserProfile.objects.filter(phone=phone).exists():
            messages.error(request, "Phone already registered")
            return redirect("home")
        if UserProfile.objects.filter(aadhaar_number=aadhaar).exists():
            messages.error(request, "Aadhaar already registered")
            return redirect("home")
        user=User.objects.create_user(
            username=username,
            email=email,
            password=password1
        )
        otp=str(random.randint(100000,999999))
        UserProfile.objects.create(
            user=user,
            phone=phone,
            aadhaar_number=aadhaar,
            otp=otp,
            is_verified=False
        )
        
        request.session['verify_user']= user.id

        messages.info(request,f"Account created. Your OTP is {otp}")

        return redirect("otp_verify")
    
    return redirect('home')


def otp_verify(request):
    user_id=request.session.get('verify_user')
    if not user_id :
        return redirect('home')
    user=User.objects.get(id=user_id)
    profile=user.userprofile
    if request.method=='POST':
        enter_otp=request.POST.get('otp')
        if enter_otp==profile.otp:
            profile.is_verified=True
            profile.otp=""
            profile.save()
            login(request,user)
            return redirect('dashboard')
        else:
            messages.info(request,'Invalid OTP')
            return redirect('otp_verify')
    return render(request,'otp_verify.html')

def login_view(request):
    if request.method=="POST":
        username=request.POST.get('username')
        password=request.POST.get('password')
        otp=request.POST.get('otp')
        user=authenticate(request,username=username,password=password)
        if user is not None:
            if not user.userprofile.is_verified:
                request.session['verify_user'] = user.id 
                messages.info(request,'Please verify your account first')
                return redirect('otp_verify')
            login(request,user)
            ActivityLog.objects.create(
                user=user.userprofile,
                action="LOGIN",
                description="User logged in"
            )
            messages.info(request,"Login successful")
            return redirect("dashboard")
        else:
            messages.info(request,"Invalid username or password")
            return redirect("home")
    return redirect("home")
@login_required
def dashboard(request):
    return render(request,'dashboard.html')
def logout_view(request):
    logout(request)
    return redirect('home')

@login_required
def upload_document(request):
    if request.method=='POST':
        document_name=request.POST.get('document_name')
        document_type=request.POST.get('document_type')
        document_file=request.FILES.get('document_file')

        if not document_file:
            messages.info(request,'Please select a file!')
            return redirect('upload.html')

        profile=request.user.userprofile

        Document.objects.create(
            owner=profile,
            document_name=document_name,
            document_type=document_type,
            document_file=document_file
        )

        ActivityLog.objects.create(
            user=profile,
            action="UPLOAD",
            description=f"Uploaded {document_name}"
        )

        messages.info(request,"Document uploaded successfully!")
        return redirect('my_documents')
    return render(request,'upload.html')
@login_required
def my_documents(request):
    profile=request.user.userprofile
    documents=Document.objects.filter(owner=profile)
    return render(request,'my_documents.html',{'documents':documents})
@login_required
def delete_document(request,doc_id):
    document=get_object_or_404(Document,id=doc_id,owner=request.user.userprofile)

    ActivityLog.objects.create(
        user=request.user.userprofile,
        action="DELETE",
        description=f"Deleted {document.document_name}"
    )
    document.delete()
    messages.info(request,"Document deleted successfully!")
    return redirect('my_documents')

@login_required
def update_document(request,doc_id):
    document=get_object_or_404(Document,id=doc_id,owner=request.user.userprofile)

    if request.method=="POST":
        document.document_name=request.POST.get('document_name')
        document.document_type=request.POST.get('document_type')

        if request.FILES.get('document_file'):
            document.document_file=request.FILES.get('document_file')

        document.save()

        ActivityLog.objects.create(
            user=request.user.userprofile,
            action="UPDATE",
            description=f"Updated {document.document_name}"
        )
        messages.info(request,"Document updated successfully!")
        return redirect('my_documents')
    return render(request,'update_document.html',{'document':document})

@login_required
def activity_log(request):
    logs=ActivityLog.objects.filter(user=request.user.userprofile).order_by('-timestamp')
    return render(request,'activity.html',{'logs':logs})

@login_required
def share_document(request, doc_id):
    document = get_object_or_404(Document, id=doc_id, owner=request.user.userprofile)

    if request.method == "POST":
        username = request.POST.get("username")

        try:
            share_user = User.objects.get(username=username)
            document.share_with.add(share_user.userprofile)

            ActivityLog.objects.create(
                user=request.user.userprofile,
                action="SHARE",
                description=f"Shared {document.document_name} with {username}"
            )

            messages.success(request, "Document shared successfully!")
        except User.DoesNotExist:
            messages.error(request, "User not found")

        return redirect("my_documents")

    return render(request, "share_document.html", {"document": document})






