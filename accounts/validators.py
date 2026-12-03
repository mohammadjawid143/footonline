from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator


def allow_only_images_validator(value):
    FileExtensionValidator(['png', 'jpg', 'jpeg'])(value)
    if value.size > 5 * 1024 * 1024:
        raise ValidationError('Image must be at most 5 MB.')
