import piexif
from PIL import Image

def get_exif_data(image_path):
    """Extracts EXIF data from an image."""
    try:
        img = Image.open(image_path)
        exif_dict = piexif.load(img.info.get('exif', b''))
        return exif_dict
    except Exception as e:
        return {}

def get_gps_and_timestamp(exif_data):
    """Extracts GPS and timestamp from EXIF data."""
    gps_info = {}
    timestamp = None

    if 'GPS' in exif_data and exif_data['GPS']:
        for tag, value in exif_data['GPS'].items():
            tag_name = piexif.TAGS['GPS'][tag]['name']
            gps_info[tag_name] = value

    if 'Exif' in exif_data:
        if piexif.ExifIFD.DateTimeOriginal in exif_data['Exif']:
            timestamp = exif_data['Exif'][piexif.ExifIFD.DateTimeOriginal].decode('utf-8')

    return gps_info, timestamp

def get_metadata_score_and_reason(gps_info, timestamp):
    """Scores metadata and provides a reason."""
    if gps_info and timestamp:
        return 100, "High confidence: GPS and timestamp present."
    elif timestamp:
        return 75, "Medium confidence: Timestamp present, but no GPS data."
    elif gps_info:
        return 60, "Medium confidence: GPS present, but no timestamp."
    else:
        return 30, "Low confidence: Metadata unavailable — confidence slightly reduced."
