from django.db import models
from django.contrib.auth.models import User
class UserProfile(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    phone=models.CharField(max_length=10,unique=True)
    aadhaar_number=models.CharField(max_length=12,unique=True)
    otp=models.CharField(max_length=6,blank=True,null=True)
    is_verified=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.user.username
class Document(models.Model):
    DOCUMENT_TYPE=('PAN','Pan Card'),('AADHAR','Aadhar Card'),('PASSPORT','Passport'),('MARKSHEET','Marksheet'),('OTHER','other')
    owner=models.ForeignKey(UserProfile,on_delete=models.CASCADE,related_name='documents')
    document_name=models.CharField(max_length=100)
    document_type=models.CharField(max_length=100,choices=DOCUMENT_TYPE)
    document_file=models.FileField(upload_to='documents/')
    share_with=models.ManyToManyField(UserProfile,blank=True,related_name='shared_docs')
    uploaded_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.document_name
class ActivityLog(models.Model):
    ACTIONS=('LOGIN','login'),('UPLOAD','upload'),('UPDATE','update'),('DELETE','delete'),('SHARE','share'),('LOGOUT','logout')
    user=models.ForeignKey(UserProfile,on_delete=models.CASCADE)
    action=models.CharField(max_length=50,choices=ACTIONS)
    description=models.CharField(max_length=255)
    timestamp=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.user.username} - {self.action}"
