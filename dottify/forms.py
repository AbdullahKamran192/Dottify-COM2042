# Any form helpers should go in this file.

from django import forms

from .models import Song, Album, DottifyUser
from django.http import HttpResponseForbidden
from django.utils.translation import gettext_lazy as _

class CreateSongForm(forms.ModelForm):
    class Meta:
        model = Song
        fields = ['title', 'length', 'album']

    title = forms.CharField(
        widget=forms.TextInput(
            attrs={'placeholder': 'Enter title', 'class' : 'form-control'}
        )
    )

    length = forms.IntegerField(
        widget=forms.NumberInput(
            attrs={'placeholder': 'Enter length', 'class': 'form-control'}
        )
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop("request")
        super(CreateSongForm, self).__init__(*args, **kwargs)
        self.fields['album'].queryset = Album.objects.all()    
    
    def clean(self):
        cleaned_data = super(CreateSongForm, self).clean()
        album = cleaned_data.get('album')

        get_logged_in_user = DottifyUser.objects.get(user=self.request.user)

        user_groups = self.request.user.groups.values_list('name', flat=True)

        if "DottifyAdmin" not in user_groups and album.artist_account != get_logged_in_user:
            raise forms.ValidationError(_("Album doesn't belong to the artist. Changes not saved."))
            #return HttpResponseForbidden("Album doesn't belong to the artist")



#class CreateAlbumForm(forms.ModelForm):
#    class Meta:
#        model = Album
#        fields = ['']
#
#    release_date = forms.DateField()