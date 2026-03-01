from django.urls import reverse
from django.contrib.auth.models import User
from dottify.models import Song, DottifyUser, Album, Playlist
from rest_framework.test import APITestCase
from rest_framework import status
from django.db.models import Sum


    
class AlbumAPITestCase(APITestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="APIsong1", length=200, album=cls.album1)
        cls.song1.save()


    def test_get_albums(self):
        album2 = Album(title="titlealbum2", artist_name="artistalbum2", artist_account=AlbumAPITestCase.dottifyuser1, retail_price=20, format="SNGL", release_date="2000-04-03")
        album2.save()

        response = self.client.get(f'/api/albums/') # 2 albums in the database. Therefore, 2 albums should be returned.

        self.assertEqual(len(response.data), Album.objects.all().count()) # number of albums the get request returns should be equal to number of albums in the database

    def test_get_album_by_id(self):
        response = self.client.get(f'/api/albums/{AlbumAPITestCase.album1.id}/')

        # test api GET album data matches the actual album data
        self.assertEqual(response.data['title'], AlbumAPITestCase.album1.title)
        self.assertEqual(response.data['artist_name'], AlbumAPITestCase.album1.artist_name)
        self.assertEqual(float(response.data['retail_price']), float(AlbumAPITestCase.album1.retail_price))
        self.assertEqual(response.data['format'], AlbumAPITestCase.album1.format)
        self.assertEqual(response.data['release_date'], AlbumAPITestCase.album1.release_date.strftime("%Y-%m-%d"))
    
    def test_delete_album(self):
        response = self.client.delete(f'/api/albums/{AlbumAPITestCase.album1.id}/')
        self.assertFalse(Album.objects.filter(id=AlbumAPITestCase.album1.id)) # Should be false as the album is delete and doesn't exist anymore.
    
    def test_update_album(self):

        form = {
            'title' : 'updatedTitleAlbum1',
            'artist_name' : AlbumAPITestCase.album1.artist_name,
            'retail_price' : AlbumAPITestCase.album1.retail_price,
            'format' : AlbumAPITestCase.album1.format,
            'release_date' : AlbumAPITestCase.album1.release_date.strftime("%Y-%m-%d")
        }

        response = self.client.put(f'/api/albums/{AlbumAPITestCase.album1.id}/', data=form) # send put request to update album's title

        self.assertEqual(Album.objects.get(id=AlbumAPITestCase.album1.id).title, 'updatedTitleAlbum1') # check if albums's title has been updated

    #/api/albums/[album id]/songs/
    # List album's songs (GET)
    def test_album_songs(self):
        song2 = Song(title="APIsong2", length=250, album=AlbumAPITestCase.album1)
        song2.save()

        response = self.client.get(f'/api/albums/{AlbumAPITestCase.album1.id}/songs/')

        self.assertEqual(len(response.data), Song.objects.filter(album=AlbumAPITestCase.album1.id).count())

    
    # /api/albums/[album id]/songs/[song id]/  
    # Get song under an album (GET)
    def test_album_songs_id(self):
        song2 = Song(title="APIsong2", length=250, album=AlbumAPITestCase.album1)
        song2.save()

        response = self.client.get(f'/api/albums/{AlbumAPITestCase.album1.id}/songs/{song2.id}/') # this should return song2 stored under the album1

        # check the song details are as expected.
        self.assertEqual(response.data['title'], song2.title)
        self.assertEqual(response.data['length'], song2.length)
        self.assertEqual(response.data['album'], song2.album.id)


class SongAPITestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="APIsong1", length=200, album=cls.album1)
        cls.song1.save()
    
    def test_get_songs(self):
        song2 = Song(title="APIsong2", length=250, album=SongAPITestCase.album1)
        song2.save()
        song3 = Song(title="APIsong3", length=300, album=SongAPITestCase.album1)
        song3.save()

        response = self.client.get(f'/api/songs/')

        self.assertEqual(len(response.data), Song.objects.all().count()) # number of songs the get request returns should be equal to number of songs in the database

    def test_get_song_by_id(self):
        response = self.client.get(f'/api/songs/{SongAPITestCase.song1.id}/')

        # check GET request values are the same as the song stored in the database.
        self.assertEqual(response.data['title'], SongAPITestCase.song1.title)
        self.assertEqual(response.data['length'], SongAPITestCase.song1.length)
        self.assertEqual(response.data['album'], SongAPITestCase.song1.album.id)
    
    def test_delete_song(self):
        response = self.client.delete(f'/api/songs/{SongAPITestCase.song1.id}/')

        self.assertFalse(Song.objects.filter(id=SongAPITestCase.song1.id)) # song with this id has been deleted. Therefore, nothing should be returned

    def test_update_song(self):
        form = {
            'title' : 'updatedAPIsong1',
            'length' : 500,
            'album' : SongAPITestCase.song1.album.id
        }

        response = self.client.put(f'/api/songs/{SongAPITestCase.song1.id}/', data=form) # send put request to update song's title and length

        self.assertEqual(Song.objects.get(id=SongAPITestCase.song1.id).title, 'updatedAPIsong1') # check if song's title has been updated
        self.assertEqual(Song.objects.get(id=SongAPITestCase.song1.id).length, 500) # check if song's length has been updated


class PlaylistAPITestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.playlist1 = Playlist(name="playlist1", visibility=2, owner=cls.dottifyuser1)
        cls.playlist1.save()
        cls.song1 = Song(title="APIsong1", length=200, album=cls.album1)
        cls.song1.save()
        cls.playlist1.songs.add(cls.song1)
    
    def test_get_playlists(self):
        playlist2 = Playlist(name="playlist2", visibility=2, owner=PlaylistAPITestCase.dottifyuser1)
        playlist2.save()
        playlist3 = Playlist(name="playlist3", visibility=2, owner=PlaylistAPITestCase.dottifyuser1)
        playlist3.save()

        response = self.client.get(f'/api/playlists/')

        self.assertEqual(len(response.data), Playlist.objects.all().count()) # There are 3 playlists in the database. Therefore, GET request should also return 3 playlists


    def test_get_playlist_by_id(self):
        song2 = Song(title="APIsong2", length=250, album=PlaylistAPITestCase.album1)
        song2.save()
        PlaylistAPITestCase.playlist1.songs.add(song2)

        response = self.client.get(f'/api/playlists/{PlaylistAPITestCase.playlist1.id}/')

        self.assertEqual(len(response.data.get('songs')), Playlist.objects.get(id=PlaylistAPITestCase.playlist1.id).songs.count()) # The playlist should contain 2 songs

        responseSong = self.client.get(f"{response.data.get('songs')[0]}") # test first song's hyperlink

        self.assertEqual(responseSong.status_code, 200) # The playlist's songs should be hyperlink to /api/songs/{id}/


    # /api/playlists/[id]/ is (GET) only. No UPDATE or DELETE requests to test


class StatisticsAPITestCase(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.playlist1 = Playlist(name="playlist1", visibility=2, owner=cls.dottifyuser1)
        cls.playlist1.save()
        cls.song1 = Song(title="APIsong1", length=200, album=cls.album1)
        cls.song1.save()
        cls.playlist1.songs.add(cls.song1)

    def test_get_statistics(self):
        response = self.client.get(f'/api/statistics/')

        # check statistics values correctly reflect the database
        self.assertEqual(response.data['user_count'], User.objects.all().count())
        self.assertEqual(response.data['album_count'], Album.objects.all().count())
        self.assertEqual(response.data['playlist_count'], Playlist.objects.all().count())

        # sum the length of all songs.
        song_total_length = Song.objects.aggregate(total=Sum('length'))

        # divide sum of all songs length by the number of songs in the database to get song length avaerage. Round both values to 2 decimals places to avoid discrepancy
        self.assertEqual(round(float(response.data['song_length_average']), ndigits=2), round(float(song_total_length.get('total') / Song.objects.all().count()), ndigits=2))

