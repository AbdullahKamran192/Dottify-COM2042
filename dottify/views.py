from django.shortcuts import render, redirect
from django.views import generic
from .models import Album, Playlist, Song, DottifyUser, Comment, Rating
from django.contrib.auth.models import User
from .forms import CreateSongForm
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin, AccessMixin
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import permission_required
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.views import redirect_to_login
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.http import HttpResponseForbidden, HttpResponseRedirect, HttpResponse
from django.utils.text import slugify
from django.db.models import Sum
import datetime
from django.utils.translation import gettext_lazy as _
# Create your views here.

class GroupRequiredMixin(AccessMixin):
    group_required = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        user_groups = request.user.groups.values_list('name', flat=True)
        print("============ user groups ===================")
        print(user_groups)
        if not any(group in user_groups for group in self.group_required):
            return self.handle_no_permission()

        return super().dispatch(request, *args, **kwargs)


#1 Album, Playlist and Song READ
class AlbumPlaylistSongReadView(generic.ListView):
    template_name = "dottify/index.html"
    context_object_name = "albums"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        user_groups = self.request.user.groups.values_list('name', flat=True)
        context["user_groups"] = user_groups

        # user is logged in
        if self.request.user.is_authenticated:
            #get user's playlists with nothing else.
            if "Artist" not in user_groups and "DottifyAdmin" not in user_groups:

                user_playlists = Playlist.objects.filter(owner=DottifyUser.objects.get(user=self.request.user))

                user_playlists_with_ratings = {}

                for playlist in user_playlists:
                    number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id).count() # filter and count the ratings belonging to this playlist
                    total_stars = Rating.objects.filter(playlist=playlist.id).aggregate(total=Sum('stars'))['total'] or 0 # filter all ratings that belong to this playlist and sum up the stars

                    past_sixty_days = datetime.datetime.now() - datetime.timedelta(days=60)

                    recent_number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).count()
                    recent_total_stars = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).aggregate(total=Sum('stars'))['total'] or 0

                    user_playlists_with_ratings[playlist] = {'all_time_average_rating' : round(float(total_stars / number_of_playlist_ratings), ndigits=1) if number_of_playlist_ratings != 0 else 0,
                                                            'recent_rating_average' : round(float(recent_total_stars / recent_number_of_playlist_ratings), ndigits=1) if recent_number_of_playlist_ratings != 0 else 0}

                context["user_playlists_with_ratings"] = user_playlists_with_ratings.items()

            if "Artist" in user_groups:
                # show only their own albums
                context["albums"] = Album.objects.filter(artist_account=DottifyUser.objects.get(user=self.request.user))

            if "DottifyAdmin" in user_groups:
                context["albums"] = Album.objects.all()
                context["songs"] = Song.objects.all()


                all_playlists = Playlist.objects.all()

                all_playlists_with_ratings = {}

                for playlist in all_playlists:
                    number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id).count() # filter and count the ratings belonging to this playlist
                    total_stars = Rating.objects.filter(playlist=playlist.id).aggregate(total=Sum('stars'))['total'] or 0 # filter all ratings that belong to this playlist and sum up the stars

                    past_sixty_days = datetime.datetime.now() - datetime.timedelta(days=60)

                    recent_number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).count()
                    recent_total_stars = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).aggregate(total=Sum('stars'))['total'] or 0

                    all_playlists_with_ratings[playlist] = {'all_time_average_rating' : round(float(total_stars / number_of_playlist_ratings), ndigits=1) if number_of_playlist_ratings != 0 else 0,
                                                                'recent_rating_average' : round(float(recent_total_stars / recent_number_of_playlist_ratings), ndigits=1) if recent_number_of_playlist_ratings != 0 else 0}

                context["all_playlists_with_ratings"] = all_playlists_with_ratings.items()
        else:
            #else if user is not logged in
            context["albums"] = Album.objects.all()

            public_playlists = Playlist.objects.filter(visibility=2)

            public_playlists_with_ratings = {}

            for playlist in public_playlists:
                number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id).count() # filter and count the ratings belonging to this playlist
                total_stars = Rating.objects.filter(playlist=playlist.id).aggregate(total=Sum('stars'))['total'] or 0 # filter all ratings that belong to this playlist and sum up the stars

                past_sixty_days = datetime.datetime.now() - datetime.timedelta(days=60)

                recent_number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).count()
                recent_total_stars = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).aggregate(total=Sum('stars'))['total'] or 0

                public_playlists_with_ratings[playlist] = {'all_time_average_rating' : round(float(total_stars / number_of_playlist_ratings), ndigits=1) if number_of_playlist_ratings != 0 else 0,
                                                           'recent_rating_average' : round(float(recent_total_stars / recent_number_of_playlist_ratings), ndigits=1) if recent_number_of_playlist_ratings != 0 else 0}

                    
            context["public_playlists_with_ratings"] = public_playlists_with_ratings.items()

        return context

    def get_queryset(self):
        return Album.objects.all()


    
# instead of fetching a query set of objects from the database.
# it will fetch an individual object based on a url parameter like id or slug field
#2 Album SEARCH
class AlbumSearchView(LoginRequiredMixin, generic.TemplateView):
    model = Album
    template_name = "dottify/album_search.html"
    login_url = '/accounts/login'

    #slug_field = "title"
    #slug_url_kwarg = "query_title"
    #query_pk_and_slug = 

    def get_queryset(self):
       return Album.objects.filter(title__icontains=self.request.GET.get('q'))

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["queried_albums"] = self.get_queryset()
        context["query"] = self.request.GET.get('q')

        return context



#3 Album CREATE
class AlbumCreateView(LoginRequiredMixin, GroupRequiredMixin, SuccessMessageMixin, generic.CreateView):
    group_required = ["Artist", "DottifyAdmin"]
    login_url = '/accounts/login'
    model = Album
    fields = ["cover_image", "title", "artist_name", "retail_price", "format", "release_date", "artist_account"]
    template_name = "dottify/album_create.html"
    success_url = "/"
    success_message = "Album successfully created"
    


#4 Album READ
class AlbumReadView(generic.DetailView):
    model = Album
    template_name = "dottify/album_read.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["songs"] = Song.objects.filter(album=kwargs['object'])
        return context


#5 Album UPDATE
class AlbumUpdateView(LoginRequiredMixin, GroupRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    group_required = ["Artist", "DottifyAdmin"]
    raise_exception = False
    login_url = '/accounts/login'

    model = Album
    fields = ['cover_image', 'title', 'artist_name', 'artist_account', 'retail_price', 'format', 'release_date']
    template_name = "dottify/album_update.html"
    success_url = '/'
    success_message = "Album successfully updated"


    def post(self, request, *args, **kwargs):
        kwargs = self.get_form_kwargs()
        user_groups = request.user.groups.values_list('name', flat=True)

        if kwargs['data'].get('artist_account'):
            artist_account = DottifyUser.objects.get(id=kwargs['data']['artist_account'])
        else:
            artist_account = None
            print(f'artist account is {artist_account}')

        #incase an artist is also a dottifyadmin
        if "Artist" in user_groups and "DottifyAdmin" not in user_groups and artist_account != DottifyUser.objects.get(user=self.request.user):
            return HttpResponseForbidden(_("Invalid artist_account provided. artist_account doesn't belong to the logged in user."))
        
        return super().post(request, *args, **kwargs)


    def get(self, request, *args, **kwargs):
        original_album = self.get_object()
        user_groups = request.user.groups.values_list('name', flat=True)

        #incase an artist is also a dottifyadmin
        if "Artist" in user_groups and "DottifyAdmin" not in user_groups and original_album.artist_account != DottifyUser.objects.get(user=self.request.user):
            return HttpResponseForbidden(_(f"Artist {request.user} does not have permission to update this album"))

        return super().get(request, *args, **kwargs)



#6 Album DELETE
class AlbumDeleteView(LoginRequiredMixin, SuccessMessageMixin, generic.DeleteView):
    model = Album
    raise_exception = False
    login_url = '/accounts/login'
    success_url = "/"
    template_name = "dottify/album_delete.html"
    success_message = "Album successfully deleted"

    def get(self, request, *args, **kwargs):
        user_groups = request.user.groups.values_list('name', flat=True)

        original_album = self.get_object()

        if not ("DottifyAdmin" in user_groups or original_album.artist_account == DottifyUser.objects.get(user=self.request.user)):
            return HttpResponseForbidden(_("You don't have permission to delete this Album"))


        return super().get(request, *args, **kwargs)


#7 Song CREATE
#@method_decorator(permission_required('dottify.add_song'), name='dispatch')
class SongCreateView(LoginRequiredMixin, GroupRequiredMixin, SuccessMessageMixin, generic.CreateView):
    group_required = ['Artist', 'DottifyAdmin']
    raise_exception = False
    login_url = '/accounts/login'  # reverse_lazy('login')
    #redirect_field_name = ''
    #permission_denied_message = 'LOL'

    model = Song
    template_name = "dottify/song_create.html"
    success_url = "/"
    success_message = "Song successfully created"
    form_class = CreateSongForm

    def get_form_kwargs(self):
        kwargs = super(SongCreateView, self).get_form_kwargs()
        kwargs['request'] = self.request
        return kwargs
    
    def form_valid(self, form):
        print('form valid was ran....')
        form.save()
        return super(SongCreateView, self).form_valid(form)
    
    def form_invalid(self, form):
        print("form is invalid")
        return HttpResponseForbidden(_("form is invaid. Album doesn't belong to the user. Changes not saved"))

    #visit for help and form_valid(), get_success_url
    #https://medium.com/@hellenwain_54279/django-class-based-views-createview-b7c7ead3085



#8 Song READ
class SongReadView(generic.DetailView):
    model = Song
    template_name = "dottify/song_read.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['comments'] = Comment.objects.filter(song=kwargs.get('object').id)


        context['parent_album'] = Album.objects.get(id=kwargs.get('object').album.id)
        return context



#9 Song UPDATE
class SongUpdateView(LoginRequiredMixin, SuccessMessageMixin, generic.UpdateView):
    raise_exception = False
    login_url = '/accounts/login'

    model = Song
    fields = ['title', 'length', 'album']
    template_name = "dottify/song_update.html"
    success_url = '/'
    success_message = "Song successfully updated"

    def post(self, request, *args, **kwargs):

        kwargs = self.get_form_kwargs()

        album = Album.objects.get(id=kwargs['data']['album'])

        user_groups = request.user.groups.values_list('name', flat=True)

        # user must be a DottifyAdmin or be the song's artist
        if not ("DottifyAdmin" in user_groups or album.artist_account == DottifyUser.objects.get(user=self.request.user)):
            return HttpResponseForbidden(_(f"Song's album doesn't belong to the logged in user ({self.request.user})."))

        return super().post(request, *args, **kwargs)
    
    
    def get(self, request, *args, **kwargs):
        original_song = self.get_object()
        user_groups = request.user.groups.values_list('name', flat=True)

        if not ("DottifyAdmin" in user_groups or original_song.album.artist_account == DottifyUser.objects.get(user=self.request.user)):
            return HttpResponseForbidden(_(f"Song's album doesn't belong to the logged in user ({self.request.user})."))
        
        return super().get(request, *args, **kwargs)
    
    def form_valid(self, form):
        return super().form_valid(form)
    
    def form_invalid(self, form):
        return HttpResponse(_("Not valid form. This is just message from the httpresponse."))



#10 Song DELETE
class SongDeleteView(LoginRequiredMixin, SuccessMessageMixin, generic.DeleteView):
    model = Song

    success_url = "/"

    template_name = "dottify/song_delete.html"
    success_message = "Song successfully deleted"

    def get(self, request, *args, **kwargs):
        user_groups = request.user.groups.values_list('name', flat=True)

        original_song = self.get_object()

        #if they are the admin or is the song's artist
        if not ("DottifyAdmin" in user_groups or original_song.album.artist_account == DottifyUser.objects.get(user=self.request.user)):
            return HttpResponseForbidden(_("You don't have permission to delete this song"))

        return super().get(request, *args, **kwargs)


#11 DottifyUser and Playlist READ
class DottifyUserPlaylistReadView(generic.TemplateView): # or use a templateview
    template_name = 'dottify/dottifyuser_playlist_read.html'

    def get(self, request, *args, **kwargs):
        dottifyuser = DottifyUser.objects.get(id=kwargs['pk'])
        user_slug = slugify(dottifyuser.display_name)

        if user_slug != kwargs['display_name_slugged']:
            return redirect(f'/users/{kwargs['pk']}/{user_slug}/')

        return super().get(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        dottifyuser = DottifyUser.objects.get(id=kwargs['pk'])

        dottify_user_playlists = Playlist.objects.filter(owner=dottifyuser.id)

        dottify_user_playlists_with_ratings = {}

        for playlist in dottify_user_playlists:
            number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id).count() # filter and count the ratings belonging to this playlist
            total_stars = Rating.objects.filter(playlist=playlist.id).aggregate(total=Sum('stars'))['total'] or 0 # filter all ratings that belong to this playlist and sum up the stars

            past_sixty_days = datetime.datetime.now() - datetime.timedelta(days=60)

            recent_number_of_playlist_ratings = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).count()
            recent_total_stars = Rating.objects.filter(playlist=playlist.id, created_at__gte=past_sixty_days).aggregate(total=Sum('stars'))['total'] or 0

            dottify_user_playlists_with_ratings[playlist] = {'all_time_average_rating' : round(float(total_stars / number_of_playlist_ratings), ndigits=1) if number_of_playlist_ratings != 0 else 0,
                                                        'recent_rating_average' : round(float(recent_total_stars / recent_number_of_playlist_ratings), ndigits=1) if recent_number_of_playlist_ratings != 0 else 0,
                                                        'playlist_songs' : playlist.songs.all()}

                
        context["dottify_user_playlists_with_ratings"] = dottify_user_playlists_with_ratings.items()
        context["display_name"] = dottifyuser.display_name


        return context



class DottifyUserPlaylistReadView2(generic.TemplateView):
    template_name = "dottify/redirect.html"

    def get(self, request, *args, **kwargs):
        dottifyuser = DottifyUser.objects.get(id=kwargs['pk'])

        user_slug = slugify(dottifyuser.display_name)


        return redirect(f'/users/{kwargs['pk']}/{user_slug}/')
        #return super().get(request, *args, **kwargs)
