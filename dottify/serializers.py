# Write your API serialisers here.
from rest_framework import serializers
from .models import Album, Song, Playlist
#from rest_framework.reverse import reverse

class SongSerializer(serializers.ModelSerializer):

    #items = AlbumSerializer(many=True, read_only=True)

    class Meta:
        model = Song
        fields = (
            'title',
            'length',
            'album'
        )

class PlaylistSerializer(serializers.ModelSerializer):

    #songs = serializers.StringRelatedField(many=True)

    #url_destination = reverse('playlist-list')

    songs = serializers.HyperlinkedRelatedField(many=True, read_only=True, view_name='song-detail')
    owner = serializers.CharField(read_only=True)
    #created_at = serializers.DateTimeField(read_only=True)
    name = serializers.CharField(read_only=True)
    visibility = serializers.IntegerField(read_only=True)


    class Meta:
        model = Playlist
        fields = (
            'name',
            'created_at',
            'songs',
            'visibility',
            'owner'
        )

class AlbumSerializer(serializers.ModelSerializer):
    #song_set = SongTitleSerializer(many=True, read_only=True)

    song_set = serializers.StringRelatedField(many=True, read_only=True)

    #slug = serializers.SlugField(read_only=True)

    #artist_name = serializers.CharField(read_only=True)

    #song_set = serializers.PrimaryKeyRelatedField(many = True, read_only=True)
    
    class Meta:
        model = Album
        fields = (
            'cover_image',
            'title',
            'artist_name',
            'retail_price',
            'format',
            'release_date',
            'slug',
            'song_set',
            )
        
        def validate_retail_price(self, value):
            if value < 0 or value > 999.99:
                raise serializers.ValidationError(
                    "Price must be greater than 0"
                )
            return value
    

class StatisticsSerializer(serializers.Serializer):
    user_count = serializers.IntegerField()
    album_count = serializers.IntegerField()
    playlist_count = serializers.IntegerField()
    song_length_average = serializers.IntegerField()