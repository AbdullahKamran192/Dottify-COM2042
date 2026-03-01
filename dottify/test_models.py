from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from dottify.models import Song, DottifyUser, Album, Playlist, Rating, Comment
from django.db import IntegrityError
from django.utils.text import slugify

class DottifyUserModelTest(TestCase):
    def test_dottify_user_str(self):
        user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        user.save()
        dottifyuser = DottifyUser(user=user, display_name="shellname")
        dottifyuser.save()

        self.assertEqual(str(dottifyuser), "shellname")


class SongModelTest(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.global_album = Album(title="shelltitle", artist_name="shellartist", retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.global_album.save()

    def test_song_values(self):
        
        song1 = Song(title="testSong1", length=100, album=self.global_album)

        self.assertEqual(song1.title, "testSong1")
        self.assertEqual(song1.length, 100)
        self.assertEqual(song1.album, self.global_album)



    def test_song_length_gte_10(self):
        song1 = Song(title="testSong1", length=100, album=self.global_album)
        song1.save()

        self.assertTrue(song1) #Song should have been created, length gte 10


    def  test_song_length_constraint(self):
        """Songs with length < 10 should not be saved"""
        invalid_song = Song(title="testSong1", length=9, album=self.global_album)

        with self.assertRaises((IntegrityError, ValidationError)):
            invalid_song.save()

    def test_song_set_position(self):
        """ position can't be set manually/programatically """

        song = Song(title="testSong1", length=100, album=self.global_album, position=10)

        with self.assertRaises((ValidationError, AssertionError)):
            song.save()

    
    def test_song_position_changed(self):
        """ Position can't be changed once assigned (automatically). """

        song = Song(title="testSong1", length=100, album=self.global_album)

        song.position = 5

        with self.assertRaises((ValidationError, AssertionError)):
            song.save()
    

class PlaylistModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser.save()
        cls.playlist = Playlist(name="nameplaylist", visibility=2, owner=cls.dottifyuser)
        cls.playlist.save()
        cls.album = Album(title="titlealbum", artist_name="artistalbum", artist_account=cls.dottifyuser, retail_price=50, format="SNGL", release_date="2010-12-12")
        cls.album.save()
    
    def test_visibility_choices_correctly_assigned_and_retreived(self):
        """
        0 HIDDEN
        1 UNLISTED
        2 PUBLIC
        """
        #user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        #dottifyuser = DottifyUser(user=user, display_name="shellname")
        hiddenPlaylist = Playlist(name="hiddenPlaylist", visibility=0, owner=PlaylistModelTest.dottifyuser)
        unlistedPlaylist = Playlist(name="unlistedPlaylist", visibility=1, owner=PlaylistModelTest.dottifyuser)
        publicPlaylist = Playlist(name="publicPlaylist", visibility=2, owner=PlaylistModelTest.dottifyuser)

        self.assertEqual(hiddenPlaylist.visibility, 0)
        self.assertEqual(unlistedPlaylist.visibility, 1)
        self.assertEqual(publicPlaylist.visibility, 2)
    
    #default playlist is hidden if no visibility provided.

    def test_default_playlist_is_hidden_if_no_visibility_provided(self):
        # if no visibility is provided. the default visibility of playlist is 'HIDDEN'
        playlist = Playlist(name="playlist_should_be_hidden", owner=PlaylistModelTest.dottifyuser)

        self.assertEqual(playlist.visibility, 0)


    def test_num_of_songs_in_playlist(self):
        song1 = Song(title="song1", length=100, album=PlaylistModelTest.album)
        song1.save()
        song2 = Song(title="song2", length=200, album=PlaylistModelTest.album)
        song2.save()
        song3 = Song(title="song3", length=300, album=PlaylistModelTest.album)
        song3.save()

        PlaylistModelTest.playlist.songs.add(song1, song2, song3)

        self.assertEqual(PlaylistModelTest.playlist.songs.count(), 3) 


class AlbumModelTest(TestCase):
    
    def test_album_retail_price_constraint(self):
        invalid_album1 = Album(title="invalid_album1", artist_name="invalid_artist1", retail_price=10000, format="SNGL", release_date="2000-14-15")
        invalid_album2 = Album(title="invalid_album2", artist_name="invalid_artist2", retail_price=-10, format="SNGL", release_date="2000-14-15")

        with self.assertRaises(ValidationError):
            invalid_album1.save()

        with self.assertRaises(ValidationError):
            invalid_album2.save()
    
    def test_title_artist_name_format_unique_constraint(self):
        album1 = Album(title="title1", artist_name="artist1", retail_price=50, format="SNGL", release_date="2005-09-12")
        album2 = Album(title="title1", artist_name="artist1", retail_price=100, format="SNGL", release_date="2005-09-12")

        album1.save()

        with self.assertRaises(ValidationError):
            album2.save()
        
        album1.delete()

    
    def test_slug_correctly_sluggified(self):
        album = Album(title="my album@123", artist_name="me", retail_price=50, format="SNGL", release_date="2005-09-12")
        album.save()

        create_slug = slugify(album.title)

        self.assertEqual(create_slug, Album.objects.get(title="my album@123").slug)

        album.delete()

    def test_correct_release_date_provided(self):
        """ release_date must not be > 6 months in the future """
        album = Album(title="albumtitle", artist_name="albumartist", retail_price=50, format="SNGL", release_date="2028-09-12")

        with self.assertRaises(ValidationError):
            album.save()


class RatingModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser.save()
        cls.playlist = Playlist(name="nameplaylist", visibility=2, owner=cls.dottifyuser)
        cls.playlist.save()

    def test_validate_rating(self):
        rating = Rating(stars=3.2, playlist=RatingModelTest.playlist)

        with self.assertRaises(ValidationError):
            rating.save()

    def test_max_min_rating(self):
        rating1 = Rating(stars=-1, playlist=RatingModelTest.playlist)
        rating2 = Rating(stars=6, playlist=RatingModelTest.playlist)

        with self.assertRaises(ValidationError):
            rating1.save()
        
        with self.assertRaises(ValidationError):
            rating2.save()
    
    def test_rating_playlist_not_null(self):
        invalid_rating = Rating(stars=4)

        with self.assertRaises((IntegrityError, ValidationError)):
            invalid_rating.save()
    
    def test_rating_deleted_when_playlist_is_deleted(self):
        # CASCADE DELETE. when a playlist is deleted, all it's ratings should also be delted.

        playlist = Playlist(name="nameplaylist", visibility=2, owner=RatingModelTest.dottifyuser)
        playlist.save()
        rating = Rating(stars=2, playlist=playlist)
        rating.save()

        playlist.delete()

        self.assertFalse(Rating.objects.filter(id=rating.id).exists())


class CommentModelTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser.save()
        cls.album = Album(title="titlealbum", artist_name="artistalbum", artist_account=cls.dottifyuser, retail_price=50, format="SNGL", release_date="2010-12-12")
        cls.album.save()
        cls.song = Song(title="titlesong", length=100, album=cls.album)
        cls.song.save()
    
    def test_comment_values(self):
        test_comment = Comment(comment_text="A test comment", song=CommentModelTest.song, owner=CommentModelTest.dottifyuser)
        test_comment.save()

        self.assertEqual(test_comment.comment_text, "A test comment")
        self.assertEqual(test_comment.song, CommentModelTest.song)
        self.assertEqual(test_comment.owner, CommentModelTest.dottifyuser)


    def test_comment_song_not_null(self):
        invalid_comment = Comment(comment_text="This comment has no song", owner=CommentModelTest.dottifyuser)

        with self.assertRaises(IntegrityError, msg="This test raises an error if the comment is not attached/belong to a song, but no error was raised."):
            invalid_comment.save()

    def test_comment_owner_not_null(self):
        invalid_comment = Comment(comment_text="This comment has no owner", song=CommentModelTest.song)

        with self.assertRaises(IntegrityError, msg="This test raises an error if the comment has no owner, but no error was raised."):
            invalid_comment.save()

    def test_comment_str(self):
        comment = Comment(comment_text="A test comment", song=CommentModelTest.song, owner=CommentModelTest.dottifyuser)

        self.assertEqual(str(comment), "A test comment")
        