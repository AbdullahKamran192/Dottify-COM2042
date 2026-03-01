# Use this file for your API viewsets only
# E.g., from rest_framework import ...


# written by Abdullah Kamran
# all the code below is practise functions based views
# for now. Later we will look at class based views
# and viewsets, which i think will go in api_views.py.


from django.http import JsonResponse
from .serializers import AlbumSerializer, SongSerializer, StatisticsSerializer, PlaylistSerializer
from .models import Album, Song, DottifyUser, Playlist
from rest_framework.response import Response
from rest_framework.decorators import api_view, action
from django.shortcuts import get_object_or_404
from django.db.models import Avg
from rest_framework import generics, viewsets
from rest_framework.views import APIView



class AlbumViewSet(viewsets.ModelViewSet):
    queryset = Album.objects.all()
    serializer_class = AlbumSerializer
    #permission_classes=[AllowAny]

    @action(detail=True, methods=['get'], url_path="songs", url_name="songs")
    def songs(self, request, pk):
         album_songs = Song.objects.filter(album_id=pk)
         serializer = SongSerializer(album_songs, many=True)

         return Response(serializer.data)
    
    @action(detail=True, methods=['get'], url_path=r'songs/(?P<song_idd>[^/.]+)')
    def song(self, request, pk, song_idd):
         #song = Song.objects.filter(id=song_idd, album_id=pk).first()

         song = get_object_or_404(Song, pk=song_idd, album_id=pk)

         serializer = SongSerializer(song)

         return Response(serializer.data)



class SongViewSet(viewsets.ModelViewSet):
     queryset = Song.objects.all()
     serializer_class = SongSerializer


class PlaylistViewSet(viewsets.ReadOnlyModelViewSet):
     queryset = Playlist.objects.all()
     serializer_class = PlaylistSerializer

     def get_queryset(self):
          return super().get_queryset().filter(visibility=2)



class StatisticsInfoAPIView(APIView):
        def get(self, request):
            users = DottifyUser.objects.all()
            albums = Album.objects.all()
            playlists = Playlist.objects.filter(visibility=2)
            songs = Song.objects.all()

            serializer = StatisticsSerializer({
                'user_count': len(users),
                'album_count': len(albums),
                'playlist_count': len(playlists),
                'song_length_average': songs.aggregate(song_length_average=Avg("length", default=0))['song_length_average']
            })

            return Response(serializer.data)