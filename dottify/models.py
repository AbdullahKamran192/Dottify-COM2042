from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import datetime
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

# Create your models here.

def validate_release_date(value):
    date_today = datetime.date.today()

    six_months = datetime.timedelta(days=180)

    if value - date_today > six_months:
        raise ValidationError(
            "%(value)s must not be greater than 180 days.",
            params={"value": value},
        )

def validate_rating(value):
    if float(value) % float(0.5) != 0:
        raise ValidationError(
            "%(value)s is not divisble by 0.5 . Ratings must be increments of 0.5",
            params={"value": value},
        )


class DottifyUser(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    display_name = models.CharField(null=False, max_length=800)


    def __str__(self):
        return self.display_name


class Album(models.Model):
    
    class optional_format(models.TextChoices):
        SNGL = "SNGL", _("Single")
        RMST = "RMST", _("Remaster")
        DLUX = "DLUX", _("Deluxe Edition")
        COMP = "COMP", _("Compilation")
        LIVE = "LIVE", _("Live Recording")

    cover_image = models.ImageField(default="no_cover.jpg", blank=True)
    title = models.CharField(null=False, max_length=800)
    artist_name = models.CharField(null=False, blank=False, max_length=800)
    artist_account = models.ForeignKey(DottifyUser, on_delete=models.SET_NULL, null=True, blank=True)
    retail_price = models.DecimalField(null=False, max_digits=5, decimal_places=2, validators=[MinValueValidator(0.0), MaxValueValidator(999.99)])
    format = models.CharField(blank=True, null=True, choices=optional_format.choices)
    release_date = models.DateField(validators=[validate_release_date])    
    slug = models.SlugField(editable=False, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['title', 'artist_name', 'format'],
                name="unique_album_artist_format"
            ),
            models.CheckConstraint(
                name='retail_price_valid',
                check=Q(retail_price__gte=0, retail_price__lte=999.99),
                violation_error_message=_("retail_price invalid: must be greater than 0.0 and less than 999.99")
            )
        ]

    def __str__(self):
        return f"{self.title}"
    
    def save(self, *args, **kwargs):
        # slug is computed automatically using the album's title
        self.slug = slugify(self.title, allow_unicode=True)

        if not self.slug:
            raise ValueError(
                (_("slug must not be null/blank"))
            )

        self.full_clean()

        super().save(*args, **kwargs)


class Song(models.Model):

    title = models.CharField(null=False, max_length=800)
    length = models.IntegerField(null=False, validators=[MinValueValidator(10)])
    position = models.PositiveIntegerField(null=True, blank=True, editable=False)
    album = models.ForeignKey(Album, related_name='song_set', on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['title', 'album'],
                name="unique_title_album"
            ),
            models.CheckConstraint(
                name='song_length_valid',
                check=Q(length__gte=10),
                violation_error_message=_("Song length must be greater than or equal to 10"),            
            )
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):

        #Check position isn't manually or programmatically assigned
        if not self.pk and self.position:
            raise AssertionError(
                _("Position can't be manually or programmatically assigned")
            )
        
        # If position is NULL. Assigning a position

        if not self.position:
            last_song = Song.objects.filter(album_id=self.album_id).order_by("position").last()
            
            if not last_song:
                self.position = 1
            else:
                self.position = last_song.position + 1


        # Check position isn't changed
        if self.pk:
            song_position_before = Song.objects.get(pk=self.pk)

            if self.position != song_position_before.position:
                raise ValidationError(_("Position can't be changed once assigned."))
            

        self.full_clean()
        return super().save(*args, **kwargs)


class Playlist(models.Model):

    class Visibility_Choices(models.IntegerChoices):
        HIDDEN = 0 , _("Hidden")
        UNLISTED = 1, _("Unlisted")
        PUBLIC = 2, _("Public")


    name = models.CharField(null=False, max_length=800)
    created_at = models.DateTimeField(auto_now_add=True)
    songs = models.ManyToManyField(Song, related_name="songs")
    visibility = models.PositiveBigIntegerField(default=Visibility_Choices.HIDDEN, choices=Visibility_Choices.choices)
    owner = models.ForeignKey(DottifyUser, on_delete=models.CASCADE)

    def __str__(self):
        return self.name
    

class Rating(models.Model):
    stars = models.DecimalField(max_digits=2, decimal_places=1, validators=[MinValueValidator(0), MaxValueValidator(5), validate_rating])
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
    

class Comment(models.Model):
    comment_text = models.TextField()
    song = models.ForeignKey(Song, on_delete=models.CASCADE)
    owner = models.ForeignKey(DottifyUser, on_delete=models.CASCADE)

    def __str__(self):
        return self.comment_text

"""
It is impossible to add a non-nullable field 'song' to comment without specifying a default. This is because the database needs something to populate existing rows.
Please select a fix:
 1) Provide a one-off default now (will be set on all existing rows with a null value for this column)
 2) Quit and manually define a default value in models.py.
 """