# Write your URL patterns here.
from django.urls import path, include
from .import views, api_views
from rest_framework.routers import DefaultRouter


urlpatterns = [
    path('api/statistics/', api_views.StatisticsInfoAPIView.as_view()),


    path('', views.AlbumPlaylistSongReadView.as_view(), name="home_page"),

    path('albums/<int:pk>/edit/', views.AlbumUpdateView.as_view(), name="album_update_url"),
    path('albums/<int:pk>/delete/', views.AlbumDeleteView.as_view(), name="album_delete_url"),
    path('albums/search/', views.AlbumSearchView.as_view(), name="album_detail"),
    path('albums/<int:pk>/', views.AlbumReadView.as_view(), name="album_read"),
    path('albums/<int:pk>/<slug:slug>/', views.AlbumReadView.as_view(), name="album_read_slug"),
    path('albums/new/', views.AlbumCreateView.as_view(), name="album_create"),
    
    path('songs/new/', views.SongCreateView.as_view(), name="song_create_url"),
    path('songs/<int:pk>/', views.SongReadView.as_view(), name="song_read_url"),
    path('songs/<int:pk>/edit/', views.SongUpdateView.as_view(), name="song_update_url"),
    path('songs/<int:pk>/delete/', views.SongDeleteView.as_view(), name="song_delete_url"),


    path('users/<int:pk>/<slug:display_name_slugged>/', views.DottifyUserPlaylistReadView.as_view(), name="user_details_url"),
    path('users/<int:pk>/', views.DottifyUserPlaylistReadView2.as_view(), name="user_details_url_2"),
]

router = DefaultRouter()
router.register('api/albums', api_views.AlbumViewSet)
router.register('api/songs', api_views.SongViewSet, basename='song')
router.register('api/playlists', api_views.PlaylistViewSet)
urlpatterns += router.urls