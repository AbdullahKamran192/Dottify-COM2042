from django.test import TestCase, SimpleTestCase
from django.contrib.auth.models import User, Group
from dottify.models import Song, DottifyUser, Album, Playlist, Comment, Rating
from django.urls import reverse



class TestAlbumCreateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumCreateView.DottifyAdminGroup)

    
    def test_correct_html_template(self):
        response = self.client.get(reverse('album_create'))
        self.assertTemplateUsed(response, 'dottify/album_create.html', 'base.html')

    
    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('album_create'))
        self.assertContains(response, 'form') # check view contains the form

    
    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()

        Song.objects.all().delete()
        Album.objects.all().delete()
        DottifyUser.objects.all().delete()
        User.objects.all().delete()


class TestAlbumReadView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="Song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumReadView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('album_read', args=(TestAlbumReadView.album1.id,)))
        self.assertTemplateUsed(response, 'dottify/album_read.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('album_read', args=(TestAlbumReadView.album1.id,)))
        self.assertContains(response, TestAlbumReadView.album1.title)
        self.assertContains(response, TestAlbumReadView.song1.title) #album details page lists the songs the album contains.
        
    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()
    

class TestAlbumDeleteView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumDeleteView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('album_delete_url', args=(TestAlbumDeleteView.album1.id,)))
        self.assertTemplateUsed(response, 'dottify/album_delete.html', 'base.html')
    
    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('album_delete_url', args=(TestAlbumDeleteView.album1.id,)))

        self.assertContains(response, f"Delete the Album {TestAlbumDeleteView.album1.title}")


    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestAlbumSearchView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumSearchView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('album_detail', query=[("q", "titlealbum1")]))
        self.assertTemplateUsed(response, 'dottify/album_search.html', 'base.html')
    
    def test_view_details_for_correct_query(self):
        response = self.client.get(reverse('album_detail', query=[("q", "titleal")])) #should return album1 since 'titleal' is containde within 'titlealbum1'

        self.assertContains(response, TestAlbumSearchView.album1.title)


    def test_view_details_for_incorrect_query(self):
        response = self.client.get(reverse('album_detail', query=[("q", "dsaf")])) # random query. Shouldn't return album since 'dsaf' isn't contained within 'titlealbum1'

        self.assertNotContains(response, TestAlbumSearchView.album1.title)
    
    def test_total_results_found(self):
        album2 = Album(title="titlealbum2", artist_name="artistalbum1", artist_account=TestAlbumSearchView.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        album3 = Album(title="title3", artist_name="artistalbum1", artist_account=TestAlbumSearchView.dottifyuser1, retail_price=10, format="SNGL", release_date="2005-12-12")

        album2.save()
        album3.save()
        
        # There are 3 albums cls.album1, album2 and album3 but only 2 albums should be returned in the response, since album3's title doesn't contain the query 'album'
        response = self.client.get(reverse('album_detail', query=[("q", "album")]))

        self.assertContains(response, "Total results found: 2") # therefore, the 'Total results found' should be 2.



    

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestAlbumUpdateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestAlbumSearchView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('album_update_url', args=(TestAlbumSearchView.album1.id,)))
        self.assertTemplateUsed(response, 'dottify/album_update.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('album_update_url', args=(TestAlbumSearchView.album1.id,)))
        self.assertContains(response, "Update the Album")
        self.assertContains(response, 'form') # check view contains the form

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestSongCreateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongCreateView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('song_create_url'))
        self.assertTemplateUsed(response, 'dottify/song_create.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('song_create_url'))
        self.assertContains(response, "Create a new song")
        self.assertContains(response, 'form') # check view contains the form

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestSongDeleteView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongDeleteView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('song_delete_url', args=(TestSongDeleteView.song1.id,)))
        self.assertTemplateUsed(response, 'dottify/song_delete.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('song_delete_url', args=(TestSongDeleteView.song1.id,)))
        self.assertContains(response, "Delete the Song")
        self.assertContains(response, 'form') # check view contains the form

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestSongReadView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongReadView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('song_read_url', args=(TestSongReadView.song1.id,)))
        self.assertTemplateUsed(response, 'dottify/song_read.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('song_read_url', args=(TestSongReadView.song1.id,)))
        #Song read page should contain the song's title, length and album.
        self.assertContains(response, "Song Read Page")
        self.assertContains(response, TestSongReadView.song1.title)
        self.assertContains(response, TestSongReadView.song1.length)
        self.assertContains(response, TestSongReadView.song1.album)

    def test_view_contains_comments(self):
        comment1 = Comment(comment_text="test comment 1", song=TestSongReadView.song1, owner=TestSongReadView.dottifyuser1)
        comment1.save()
        response = self.client.get(reverse('song_read_url', args=(TestSongReadView.song1.id,)))

        self.assertContains(response, comment1.comment_text)

        self.assertNotContains(response, "This Song has no comments") # Since this song does have a comment, this message should not be displayed

        self.assertEqual(len(response.context['comments']), 1) # There should only be 1 comment

        self.assertContains(response, TestSongReadView.dottifyuser1.display_name) # Should display the name of the owner who left the comment.



    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestSongUpdateView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestSongUpdateView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('song_update_url', args=(TestSongUpdateView.song1.id,)))
        self.assertTemplateUsed(response, 'dottify/song_update.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('song_update_url', args=(TestSongUpdateView.song1.id,)))
        self.assertContains(response, "Update the Song")
        self.assertContains(response, 'form') # check view contains the form

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()

    
class TestHomePage(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.song1 = Song(title="song1", length=100, album=cls.album1)
        cls.song1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestHomePage.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('home_page'))
        self.assertTemplateUsed(response, 'dottify/index.html', 'base.html')

    def test_view_contains_correct_details(self):
        response = self.client.get(reverse('home_page'))
        self.assertContains(response, "Home Page")

    def test_view_contains_songs(self):
        response = self.client.get(reverse('home_page'))
        self.assertContains(response, "All songs")
        self.assertContains(response, TestHomePage.song1.title)
        self.assertEqual(len(response.context["songs"]), 1) # There is only 1 song in the database. Therefore, only 1 song should be listed under "All songs" on the home page.

    def test_view_contains_albums(self):
        response = self.client.get(reverse('home_page'))
        self.assertContains(response, "All albums")
        self.assertContains(response, TestHomePage.album1.title)
        self.assertEqual(len(response.context["albums"]), 1)

    def test_view_contains_playlists(self):
        response = self.client.get(reverse('home_page'))
        self.assertContains(response, "All playlists")
        self.assertEqual(len(response.context["all_playlists_with_ratings"]), 0) # There should be no playlists listed on the homepage, since no playlists have been created.

    def test_view_contains_ratings_for_playlists_displayed(self):
        playlist1 = Playlist(name="test_playlist1", visibility=2, owner=TestHomePage.dottifyuser1)
        playlist1.save()

        rating1 = Rating(stars=5, playlist=playlist1)
        rating2 = Rating(stars=4, playlist=playlist1)
        rating1.save()
        rating2.save()

        rating3 = Rating(stars=3, playlist=playlist1)
        rating3.save()

        rating3.created_at = "2024-10-10" # manually changing the date to an older date to test recent average rating
        rating3.save()

        response = self.client.get(reverse('home_page'))

        self.assertContains(response, "Average rating of all time")
        self.assertContains(response, "Recent rating average (last 60 days):")

        playlist, ratings = list(response.context['all_playlists_with_ratings'])[0]
        #rating of 4 should be displayed. (5 + 4 + 3) / 3 = 4
        self.assertEqual(ratings['all_time_average_rating'], 4)

        # rating of 4.5 should be displayed. (5 + 4) / 2 = 4.5
        self.assertEqual(ratings["recent_rating_average"], 4.5)
    
    def test_total_results_found(self):
        album2 = Album(title="titlealbum2", artist_name="artistalbum1", artist_account=TestHomePage.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        album3 = Album(title="title3", artist_name="artistalbum1", artist_account=TestHomePage.dottifyuser1, retail_price=10, format="SNGL", release_date="2005-12-12")

        album2.save()
        album3.save()

        response = self.client.get(reverse('home_page'))

        self.assertContains(response, "Total results found: 3") # there are 3 albums, cls.album1, album2 and album3.


    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()


class TestDottifyUsersDetailView(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.DottifyAdminGroup, cls.created = Group.objects.get_or_create(name='DottifyAdmin')

        cls.user = User.objects.create_user(username="shelluser", email="shelluser@gmail.com", password="shelluser123")
        cls.user.save()
        cls.dottifyuser1 = DottifyUser(user=cls.user, display_name="shellname")
        cls.dottifyuser1.save()
        cls.album1 = Album(title="titlealbum1", artist_name="artistalbum1", artist_account=cls.dottifyuser1, retail_price=50, format="SNGL", release_date="1999-12-12")
        cls.album1.save()
        cls.playlist1 = Playlist(name="playlist1", visibility=2, owner=TestDottifyUsersDetailView.dottifyuser1)
        cls.playlist1.save()

    def setUp(self):
        self.client.login(username='shelluser', password='shelluser123')
        self.user.groups.add(TestDottifyUsersDetailView.DottifyAdminGroup)

    def test_correct_html_template(self):
        response = self.client.get(reverse('user_details_url', args=(TestDottifyUsersDetailView.dottifyuser1.id, TestDottifyUsersDetailView.dottifyuser1.display_name)))
        self.assertTemplateUsed(response, 'dottify/dottifyuser_playlist_read.html', 'base.html')
    
    def test_hello_user_message(self):
        response = self.client.get(reverse('user_details_url', args=(TestDottifyUsersDetailView.dottifyuser1.id, TestDottifyUsersDetailView.dottifyuser1.display_name)))
        self.assertContains(response, f'Hello, {TestDottifyUsersDetailView.dottifyuser1.display_name}')
    
    def test_list_user_playlists(self):
        response = self.client.get(reverse('user_details_url', args=(TestDottifyUsersDetailView.dottifyuser1.id, TestDottifyUsersDetailView.dottifyuser1.display_name)))
        self.assertContains(response, TestDottifyUsersDetailView.playlist1.name) # View should contain playlists belonging to this dottify user.

    def test_view_contains_ratings_for_playlists_displayed(self):
        rating1 = Rating(stars=5, playlist=TestDottifyUsersDetailView.playlist1)
        rating2 = Rating(stars=4, playlist=TestDottifyUsersDetailView.playlist1)
        rating1.save()
        rating2.save()

        ratings3 = Rating(stars=3, playlist=TestDottifyUsersDetailView.playlist1)
        ratings3.save()

        ratings3.created_at = "2024-10-10" # manually changing the date to an older date to test recent average rating (past 60 days)
        ratings3.save()

        response = self.client.get(reverse('user_details_url', args=(TestDottifyUsersDetailView.dottifyuser1.id, TestDottifyUsersDetailView.dottifyuser1.display_name)))

        self.assertContains(response, "Average rating of all time")
        self.assertContains(response, "Recent rating average (last 60 days):")

        playlist, ratings = list(response.context['dottify_user_playlists_with_ratings'])[0]

        #rating of 4 should be displayed. (5 + 4 + 3) / 3 = 4
        self.assertEqual(ratings['all_time_average_rating'], 4)

        # rating of 4.5 should be displayed. (5 + 4) / 2 = 4.5
        self.assertEqual(ratings["recent_rating_average"], 4.5)

    def tearDown(self):
        self.user.groups.clear()
        self.client.logout()