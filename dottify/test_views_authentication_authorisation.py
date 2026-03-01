from django.test import TestCase, SimpleTestCase
from django.contrib.auth.models import User, Group
from dottify.models import Song, DottifyUser, Album
from django.urls import reverse


# class TestHomePage(SimpleTestCase):
    
#     def test_homepage_status_code(self):
#         response = self.client.get('/')
#         self.assertEqual(response.status_code, 200)

#     def test_homepage_uses_correct_template(self):
#         response = self.client.get('/')
#         self.assertTemplateUsed(response, 'index.html')

#     def test_homepage_contains_welcome_message(self):
#         response = self.client.get('/')
#         self.assertContains(response, 'Welcome to our store') #'Welcome to our store' was taken from the html page. any text can be used.


# class TestSongsPage(TestCase):
#     def setUp(self):
#         self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
#         self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
#         self.album1 = Album(title="shelltitle", artist_name="shellartist", artist_account=self.dottifyuser1, retail_price=50, format="Single", release_date=1999-12-12)

#         Song.objects.create(title="testSong1", length=100, album=self.album1)
#         #Song.objects.create(title="testSong2", length=200, album=self.album1)

#     def test_Songs_uses_correct_template(self):
#         response = self.client.get(reverse('song_read_url'))
#         self.assertTemplateNotUsed(response, 'song_read.html')
    
#     def test_songs_context(self):
#         response = self.client.get(reverse('song_read_url'))
#         self.assertEqual(len(response.context['products']), 1) # the context['products'] = ... we send to the template. Only 1 song should be displayed
#         self.assertContains(response, "testSong1") # the view should contain the song title
#         self.assertNotContains(response, "No songs available") # this is probably no needed (extra work). if you decide to add {% empty %} <p1> No songs available</p>
    
#     #again idk if i should add. redunant (extra work)
#     def test_products_view_no_products(self):
#         Song.objects.all().delete()
#         response = self.client.get(reverse('song_read_url'))
#         self.assertNotContains(response, "No songs available")
#         self.assertEqual(len(response.context['products']), 0) #0 because no products in the database
#         #self.assertRedirects


class TestSongReadView(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

        self.song1 = Song(title="Song1", length=100, album=self.album1)
        self.song1.save()

    # Page status code
    def test_song_page_status_code(self):
        response = self.client.get(reverse('song_read_url', args=(self.song1.id,)))
        self.assertEqual(response.status_code, 200)
    
    # Page template
    def test_song_page_uses_correct_template(self):
        response = self.client.get('/')
        #self.assertTemplateUsed(response, 'index.html')
        #self.assertTemplateUsed(response, 'base.html')
        self.assertTemplateUsed(response, 'dottify/index.html', 'base.html')

    # Page details
    def test_page_contains_song_details(self):
        response = self.client.get(reverse('song_read_url', args=(self.song1.id,)))
        self.assertContains(response, 'Song Read Page')
        self.assertContains(response, "Song1") # the view should contain the song title
        self.assertEqual(response.context['song'], self.song1) # test contans song object/title
        self.assertEqual(response.context['parent_album'], self.album1)
    
    def test_songs_context(self):
        response = self.client.get(reverse('song_read_url', args=(self.song1.id,)))

        self.assertEqual(response.context['song'], self.song1)
        self.assertEqual(response.context['parent_album'], self.album1)
        self.assertContains(response, "Song1") # the view should contain the song title
        self.assertNotContains(response, "No songs available") # this is probably no needed (extra work). if you decide to add {% empty %} <p1> No songs available</p>

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestSongCreateView(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

        # self.song1 = Song(title="Song1", length=100, album=self.album1)
        # self.song1.save()

    def test_view_inaccessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('song_create_url'))
        self.assertEqual(response.status_code, 302) # view is inaccessible. Redirect/302 user to log in page

    def test_user_not_in_required_groups_not_allowed_to_create_song(self):
        self.client.login(username='shelluser', password='shelluser123')

        response = self.client.get(reverse('song_create_url'))
        self.assertEqual(response.status_code, 403) # 403 forbidden. User is logged in but doens't have permission to create song

        self.client.logout()
    
    def test_artist_user_can_create_song(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongCreateView.ArtistGroup)

        response = self.client.get(reverse('song_create_url'))
        self.assertEqual(response.status_code, 200)

        self.user.groups.remove(TestSongCreateView.ArtistGroup)
        self.client.logout()

    def test_dottify_admin_user_can_create_song(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongCreateView.DottifyAdminGroup)

        response = self.client.get(reverse('song_create_url'))
        self.assertEqual(response.status_code, 200)

        self.user.groups.remove(TestSongCreateView.DottifyAdminGroup)
        self.client.logout()

    def test_song_create_post(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongCreateView.DottifyAdminGroup)

        response = self.client.post(reverse('song_create_url'), {'title': 'Song2', 'length' : 200, 'album' : self.album1.id})

        self.assertEqual(response.status_code, 302) # if song successfully created, user should be redirected.

        self.assertTrue(Song.objects.get(title='Song2'))
    
    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestSongUpdateView(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()
    
    def test_view_inaccessible_for_logged_out_users(self):
        song = Song(title="testSong", length=100, album=self.album1)
        song.save()
        # User not logged in
        response = self.client.get(reverse('song_update_url', args=(song.id,)))
        self.assertEqual(response.status_code, 302) # view is inaccessible. Redirect/302 user to log in page

    def test_song_album_does_not_belong_to_user(self):
        self.client.login(username='shelluser', password='shelluser123')
        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        song = Song(title="testSong", length=100, album=album)
        song.save()

        response = self.client.get(reverse('song_update_url', args=(song.id,)))

        self.assertEqual(response.status_code, 403) # User doesn't own the song's album. 403 Access Forbidden

        self.client.logout()
    
    def test_user_who_owns_the_song_can_get_view_and_update_song(self):
        self.client.login(username='shelluser', password='shelluser123')
        
        song = Song(title="song", length=100, album=self.album1)
        song.save()

        response = self.client.get(reverse('song_update_url', args=(song.id,))) # user owns the song's album. Therefore, can access the view

        self.assertEqual(response.status_code, 200)

        # Post song update

        response = self.client.post(reverse('song_update_url', args=(song.id,)), {'title': 'songUpdated', 'length' : 250, 'album' : self.album1.id})

        self.assertTrue(Song.objects.get(title="songUpdated", length=250)) # test the song has successfully been updated

        self.client.logout()

    def test_dottify_admin_can_get_view_and_update_any_song(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongUpdateView.DottifyAdminGroup)

        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        song = Song(title="testSong", length=100, album=album)
        song.save()

        response = self.client.get(reverse('song_update_url', args=(song.id,)))

        self.assertEqual(response.status_code, 200) # Dottify user can update song, despite song's album not belonging to them.

        # Post song update

        response = self.client.post(reverse('song_update_url', args=(song.id,)), {'title': 'Song2Updated', 'length' : 300, 'album' : self.album1.id})

        self.assertTrue(Song.objects.get(title="Song2Updated", length=300)) # test the song has been updated

        self.user.groups.remove(TestSongUpdateView.DottifyAdminGroup)
        self.client.logout()

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestSongDeleteView(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()
    
    def test_view_inaccessible_for_logged_out_users(self):
        song = Song(title="testSong", length=100, album=self.album1)
        song.save()
        # User not logged in
        response = self.client.get(reverse('song_delete_url', args=(song.id,)))
        self.assertEqual(response.status_code, 302) # view should be inaccessible. Redirect/302 user to log in page

    def test_song_album_does_not_belong_to_user(self):
        self.client.login(username='shelluser', password='shelluser123')
        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        song = Song(title="testSong", length=100, album=album)
        song.save()

        response = self.client.get(reverse('song_delete_url', args=(song.id,)))

        self.assertEqual(response.status_code, 403) # User doesn't own the song's album. 403 Access Forbidden

        self.client.logout()

    def test_user_who_owns_the_song_can_view_and_delete_song(self):
        self.client.login(username='shelluser', password='shelluser123')

        song = Song(title="song", length=100, album=self.album1)
        song.save()

        response = self.client.get(reverse('song_delete_url', args=(song.id,))) # user owns the song's album. Therefore, can access the view

        self.assertEqual(response.status_code, 200)

        # Post song delete

        response = self.client.post(reverse('song_delete_url', args=(song.id,)))

        self.assertQuerySetEqual(Song.objects.filter(id=song.id), []) # empty list. Song should not be returned, since it's deleted.

        self.client.logout()

    def test_dottify_admin_can_get_view_and_delete_any_song(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongDeleteView.DottifyAdminGroup)  

        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        song = Song(title="testSong", length=100, album=album)
        song.save()

        response = self.client.get(reverse('song_delete_url', args=(song.id,)))

        self.assertEqual(response.status_code, 200) # Dottify user can access delete song view, despite song's album not belonging to them.

        # Post song delete

        response = self.client.post(reverse('song_delete_url', args=(song.id,)))

        self.assertQuerySetEqual(Song.objects.filter(id=song.id), []) # empty list. Song should not be returned, since it's deleted.
        

        self.user.groups.remove(TestSongDeleteView.DottifyAdminGroup)
        self.client.logout()


    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()



class TestAlbumCreateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()
    
    def test_view_inaccessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('album_create'))
        self.assertEqual(response.status_code, 302) # view should be inaccessible. Redirect/302 user to log in page
        
    def test_user_not_in_required_groups_not_allowed_to_create_album(self):
        self.client.login(username='shelluser', password='shelluser123')

        response = self.client.get(reverse('album_create'))
        self.assertEqual(response.status_code, 403) # 403 forbidden. User is logged in but doens't have permission to create an album

        self.client.logout()

    def test_artist_user_can_create_album(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumCreateView.ArtistGroup)

        response = self.client.get(reverse('album_create'))
        self.assertEqual(response.status_code, 200)

        self.user.groups.remove(TestAlbumCreateView.ArtistGroup)
        self.client.logout()

    def test_dottify_admin_user_can_create_album(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumCreateView.DottifyAdminGroup)

        response = self.client.get(reverse('album_create'))
        self.assertEqual(response.status_code, 200)

        self.user.groups.remove(TestAlbumCreateView.DottifyAdminGroup)
        self.client.logout()

    def test_album_create_post(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumCreateView.DottifyAdminGroup)

        response = self.client.post(reverse('album_create'), {'title': 'album1', 'artist_name': 'artist1', 'retail_price': 10, 'format': 'SNGL', 'release_date': '2000-12-12'})

        self.assertEqual(response.status_code, 302) # if album successfully created, user should be redirected.

        self.assertTrue(Album.objects.get(title='album1', artist_name='artist1')) # test album exists in the database

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestAlbumDeleteView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    def test_view_inaccessible_for_logged_out_users(self):
        album = Album(title="album", artist_name="artist", retail_price=10, format="SNGL", release_date="1990-06-10")
        album.save()

        # User not logged in
        response = self.client.get(reverse('album_delete_url', args=(album.id,)))

        self.assertEqual(response.status_code, 302) # view should be inaccessible. Redirect/302 user to log in page

    def test_album_does_not_belong_to_user(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumDeleteView.ArtistGroup)

        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        response = self.client.get(reverse('album_delete_url', args=(album.id,)))

        self.assertEqual(response.status_code, 403) # User doesn't own the album. 403 Access Forbidden

        self.user.groups.clear()
        self.client.logout()
    
    def test_user_who_owns_the_album_can_view_and_delete(self):
        self.client.login(username='shelluser', password='shelluser123')

        response = self.client.get(reverse('album_delete_url', args=(self.album1.id,))) # user owns the album. Therefore, can access the view

        self.assertEqual(response.status_code, 200)

        # Post album delete

        response = self.client.post(reverse('album_delete_url', args=(self.album1.id,)))

        self.assertQuerySetEqual(Album.objects.filter(id=self.album1.id), []) # empty list. Album should not be returned, since it's deleted.

        self.client.logout()
    
    def test_dottify_admin_can_get_view_and_delete_any_album(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumDeleteView.DottifyAdminGroup)  

        # Album doesn't belong to any user but dottify admin should still be able to edit
        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12") 
        album.save()

        response = self.client.get(reverse('album_delete_url', args=(album.id,)))

        self.assertEqual(response.status_code, 200) # Dottify user can access delete album view, despite album not belonging to them.

        # Post album delete

        response = self.client.post(reverse('album_delete_url', args=(album.id,)))

        self.assertQuerySetEqual(Album.objects.filter(id=album.id), []) # empty list. Album should not be returned, since it's deleted.

        self.user.groups.remove(TestAlbumDeleteView.DottifyAdminGroup)
        self.client.logout()

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestAlbumUpdateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    def test_view_inaccessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('album_update_url', args=(self.album1.id,)))
        self.assertEqual(response.status_code, 302) # view is inaccessible. Redirect/302 user to log in page

    def test_album_does_not_belong_to_user(self):
        self.client.login(username='shelluser', password='shelluser123')

        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        response = self.client.get(reverse('album_update_url', args=(album.id,)))

        self.assertEqual(response.status_code, 403) # User doesn't own the album. 403 Access Forbidden

        self.client.logout()

    def test_user_who_owns_the_album_can_get_view_and_update_album(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumUpdateView.ArtistGroup)

        response = self.client.get(reverse('album_update_url', args=(self.album1.id,))) # user is in the artist group and owns the song. Therefore, can access the view

        self.assertEqual(response.status_code, 200)


        # Post album update

        # tests form
        form_data = {'title': 'updatedAlbum',
                    'artist_name' : 'updatedArtist',
                    'artist_account': self.dottifyuser1.id,
                    'retail_price': 20, 'format': 'SNGL',
                    'release_date': '2005-06-08'}

        response = self.client.post(reverse('album_update_url', args=(self.album1.id,)), data= form_data)

        updatedAlbum = Album.objects.get(id=self.album1.id)

        #check if song has successfully been updated
        self.assertEqual(updatedAlbum.title, 'updatedAlbum')
        self.assertEqual(updatedAlbum.artist_name, 'updatedArtist') 

        self.user.groups.clear()
        self.client.logout()

    def test_dottify_admin_can_get_view_and_update_any_album(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumUpdateView.DottifyAdminGroup)

        # newly created album doesn't belong to anyone but dottify admin should still be able to update
        album = Album(title="album", artist_name="album_artist", retail_price=10, format="SNGL", release_date="2000-11-12")
        album.save()

        response = self.client.get(reverse('album_update_url', args=(album.id,)))

        self.assertEqual(response.status_code, 200) # Dottify user can update album, despite album not belonging to them.

        # Post album update

        response = self.client.post(reverse('album_update_url', args=(album.id,)), {'title': 'updatedAlbum', 'artist_name' : 'updatedArtist', 'artist_account': self.dottifyuser1.id, 'retail_price': 20, 'format': 'SNGL', 'release_date': '2005-06-08'})

        self.assertTrue(Album.objects.get(id=album.id, title='updatedAlbum', artist_name='updatedArtist')) # test the album has been updated

        self.user.groups.clear()
        self.client.logout()

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestAlbumReadView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    """ Everyone should be allowed access to album read page. """

    def test_view_accessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('album_read', args=(self.album1.id,)))
        self.assertEqual(response.status_code, 200) # User should be given access since your not required to be logged in to view the album read page
    
    def test_view_accessible_for_user_not_in_any_groups(self):
        self.client.login(username='shelluser', password='shelluser123')

        # user logged in and not in any groups. Should still be able to access the view
        response = self.client.get(reverse('album_read', args=(self.album1.id,)))
        self.assertEqual(response.status_code, 200)

        self.client.logout()

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestAlbumSearchView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    def test_view_inaccessible_for_logged_out_users(self):
        # User not logged in. User must be logged in to access the view
        response = self.client.get(reverse('album_detail'))
        self.assertEqual(response.status_code, 302) # view is inaccessible. Redirect/302 user to log in page

    # 'This route will return all matching albums, regardless of whether the user is an Artist.'
    # anyone should be able to access this view, no specific group required
    def test_view_accessible_for_user_not_in_any_groups(self):
        self.client.login(username='shelluser', password='shelluser123')

        # /album/search/?q=  no specific query. Just testing if logged in user with no groups assigned can still access the view
        response = self.client.get(reverse('album_detail', query=[("q", "")]))
        self.assertEqual(response.status_code, 200)

        self.client.logout()


    
    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()



class TestHomePage(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    """ Everyone should be allowed access to homepage. The content of homepage will differ based on user type, which is tested seperately. """

    def test_view_accessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('home_page'))
        self.assertEqual(response.status_code, 200) # User should be given access since your not required to be logged in to view the homepage
    
    def test_view_accessible_for_user_not_in_any_groups(self):
        self.client.login(username='shelluser', password='shelluser123')

        # user logged in and not in any groups. Should still be able to access the view
        response = self.client.get(reverse('home_page'))
        self.assertEqual(response.status_code, 200)

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()

class TestDottifyUsersDetailView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')
        cls.ArtistGroup, cls.created = Group.objects.get_or_create(name='Artist')

    def setUp(self):
        self.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        self.user.save()
        self.dottifyuser1 = DottifyUser(user=self.user, display_name="shellname")
        self.dottifyuser1.save()
        self.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=self.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        self.album1.save()

    def test_view_accessible_for_logged_out_users(self):
        # User not logged in
        response = self.client.get(reverse('user_details_url', args=(self.dottifyuser1.id, self.dottifyuser1.display_name)))
        self.assertEqual(response.status_code, 200)

    def test_view_accessible_for_user_not_in_any_groups(self):
        self.client.login(username='shelluser', password='shelluser123')

        # user logged in and not in any groups. Should still be able to access the view
        response = self.client.get(reverse('user_details_url', args=(self.dottifyuser1.id, self.dottifyuser1.display_name)))
        self.assertEqual(response.status_code, 200)

    def tearDown(self):
        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()