from django import forms
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Post , Comment



class PostCreateUpdateForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('body',)





class CommentCreateForm(forms.ModelForm):
    class Meta:
        model = Comment  # ⬅️ ۲. این خط را اضافه کنید
        fields = ('body',)
        widgets = {
            'body': forms.Textarea(attrs={'class': 'form-control'}),

        }




class CommentReplyForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('body',)




class PostSearchForm(forms.Form):
    search = forms.CharField()