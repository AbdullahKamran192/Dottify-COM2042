from django.contrib import admin
from .models import Album, Song, Playlist, DottifyUser, Rating, Comment
import data_wizard

# Register your models here.

admin.site.register(Album)
admin.site.register(Song)
admin.site.register(Playlist)
admin.site.register(DottifyUser)
admin.site.register(Rating)
admin.site.register(Comment)

data_wizard.register(Album)
data_wizard.register(Song)
data_wizard.register(Playlist)
data_wizard.register(DottifyUser)
data_wizard.register(Rating)
data_wizard.register(Comment)
