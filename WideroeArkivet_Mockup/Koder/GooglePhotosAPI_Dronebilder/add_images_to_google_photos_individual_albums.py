import json
import httpx
from pathlib import Path
from google_apis import create_service
from googleapiclient.errors import HttpError
import os
from datetime import datetime

#tutorial : https://www.youtube.com/watch?v=vbHp_FiJXqA


WORKING_DIRECTORY = '<PATH_TO_REPO>/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder'
RESOURCE_DIRECTORY = '<NETWORK_RESOURCE_DIRECTORY>'
CLIENT_SECRET_FILE = './client_secret.json'
API_NAME = 'photoslibrary'
API_VERSION = 'v1'
SCOPES = ['https://www.googleapis.com/auth/photoslibrary.sharing',
          'https://www.googleapis.com/auth/photoslibrary.appendonly',
          'https://www.googleapis.com/auth/photoslibrary.readonly',
          'https://www.googleapis.com/auth/photoslibrary.readonly.appcreateddata']


def read_share_links_file():
    share_links_path = Path('./share_links.txt')
    if share_links_path.exists():
        with open(share_links_path, 'r') as f:
            print('Reading share links from file')
            return json.load(f)
    else:
        return {}

def write_share_links_file(share_links):
    with open('./share_links.txt', 'w') as f:
        json.dump(share_links, f)

def get_existing_sharable_link(album_name, share_links):
    return share_links.get(album_name)

def update_share_links(album_name, shareable_link, share_links):
    share_links[album_name] = shareable_link
    write_share_links_file(share_links)


def get_album_id_by_album_title(service, album_title):
    response = service.albums().list(pageSize=50).execute()
    albums = response.get('albums', [])  # Default to empty list if 'albums' key is not found
    nextPageToken = response.get('nextPageToken')
    while nextPageToken:
        print('fetching next page')
        response = service.albums().list(pageSize=50, pageToken=nextPageToken).execute()
        additional_albums = response.get('albums')
        if additional_albums:  # Check if additional_albums is not None
            albums.extend(additional_albums)
        nextPageToken = response.get('nextPageToken')
    for album in albums:
        if album['title'] == album_title:
            album_id = album['id']
            print(f'Album {album_title} already exists with id {album_id}')
            return album_id
    return False


def share_album(service, album_id):
    """Create a shareable link for an album"""
    try:
        share_response = service.albums().share(
            albumId=album_id,
            body={
                'sharedAlbumOptions': {
                    'isCollaborative': False,
                    'isCommentable': False
                }
            }
        ).execute()
        shareable_link = share_response.get('shareInfo', {}).get('shareableUrl')
        if shareable_link:
            print(f'Successfully created share link: {shareable_link}')
            return shareable_link
        else:
            print('No shareable URL found in response')
            return None
    except HttpError as error:
        print(f'Error sharing album: {error}')
        return None


def create_album_and_upload_files(service, token, directory, share_links):
    local_directory_images = get_image_paths_in_directory(directory)
    album_ids = []
    for image in local_directory_images:
        # Skip 2025+ images as they're handled separately
        try:
            date_str = image.stem.split('_')[0]
            image_date = datetime.strptime(date_str, '%Y-%m-%d')
            if image_date.year >= 2025:
                print(f'Skipping 2025+ image in individual album creation: {image.name}')
                continue
        except (ValueError, IndexError):
            # If we can't parse the date, skip the image
            print(f'Could not parse date from filename: {image.name}, skipping')
            continue
            
        if image.name in share_links:
            print(f'Album {image.name} already exists with link {share_links[image.name]}')
            continue
        album_id = get_album_id_by_album_title(service, image.name)
        if album_id == False:
            # Creating an album
            request_body = {
                'album': {'title': image.name}
            }
            response = service.albums().create(body=request_body).execute()
            album_id = response['id']
            print(f'Album {image.name} created with id {album_id}')
            # Uploading files to the album
            headers = {
                'Authorization': 'Bearer ' + token,
                'Content-type': 'application/octet-stream',
                'X-Goog-Upload-File-Name': image.name,
                'X-Goog-Upload-Protocol': 'raw',
            }
            img_bytes = open(image, 'rb').read()
            try:
                response = httpx.post('https://photoslibrary.googleapis.com/v1/uploads', 
                                    headers=headers, 
                                    data=img_bytes,
                                    timeout=300.0)
                upload_token = response.text
                print('Uploading', image.name)
                new_media_item = {
                    'description': image.name + ' description',
                    'simpleMediaItem': {'uploadToken': upload_token}
                }
                request_body = {
                    'albumId': album_id,
                    'newMediaItems': [new_media_item],
                }
                response = service.mediaItems().batchCreate(body=request_body).execute()
                print('Upload complete', image.name)
            except httpx.TimeoutException:
                print(f'Timeout while uploading {image.name}. File might be too large.')
                continue
            except Exception as e:
                print(f'Error uploading {image.name}: {str(e)}')
                continue
        
        # Create share link for the album (whether newly created or existing)
        print(f'Creating share link for album {image.name}')
        shareable_link = share_album(service, album_id)
        
        if shareable_link:
            update_share_links(image.name, shareable_link, share_links)
        else:
            print(f'Failed to create share link for {image.name}')
            # Fallback to productUrl if sharing fails
            try:
                album = service.albums().get(albumId=album_id).execute()
                album_link = album.get('productUrl')
                update_share_links(image.name, album_link, share_links)
            except Exception as e:
                print(f'Failed to get productUrl for {image.name}: {str(e)}')
        
        album_ids.append(album_id)
    return share_links


def create_2025_album_and_upload_files(service, token, directory, share_links):
    """Upload all 2025+ photos to a single '2025' album and leave share links empty"""
    local_directory_images = get_image_paths_in_directory(directory)
    
    # Filter out 2024 images and get 2025+ images
    images_2025_plus = []
    for image in local_directory_images:
        try:
            # Extract date from filename (assuming format: YYYY-MM-DD_filename.ext)
            date_str = image.stem.split('_')[0]
            image_date = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Skip 2024 images
            if image_date.year == 2024:
                print(f'Skipping 2024 image: {image.name}')
                continue
                
            # Include 2025+ images
            if image_date.year >= 2025:
                images_2025_plus.append(image)
                print(f'Including 2025+ image: {image.name} (from {image_date.year})')
        except (ValueError, IndexError):
            # If we can't parse the date, skip the image
            print(f'Could not parse date from filename: {image.name}, skipping')
            continue
    
    if not images_2025_plus:
        print('No 2025+ images found to upload')
        return share_links
    
    # Check if "2025" album already exists
    album_id = get_album_id_by_album_title(service, "2025")
    if album_id == False:
        # Create the "2025" album
        request_body = {
            'album': {'title': "2025"}
        }
        response = service.albums().create(body=request_body).execute()
        album_id = response['id']
        print(f'Album "2025" created with id {album_id}')
    
    # Upload all 2025+ images to the "2025" album
    for image in images_2025_plus:
        # Skip if image already has a share link
        if image.name in share_links and share_links[image.name]:
            print(f'Image {image.name} already has share link, skipping upload')
            continue
            
        print(f'Uploading {image.name} to "2025" album')
        
        headers = {
            'Authorization': 'Bearer ' + token,
            'Content-type': 'application/octet-stream',
            'X-Goog-Upload-File-Name': image.name,
            'X-Goog-Upload-Protocol': 'raw',
        }
        
        try:
            img_bytes = open(image, 'rb').read()
            response = httpx.post('https://photoslibrary.googleapis.com/v1/uploads', 
                                headers=headers, 
                                data=img_bytes,
                                timeout=300.0)
            upload_token = response.text
            
            new_media_item = {
                'description': image.name + ' description',
                'simpleMediaItem': {'uploadToken': upload_token}
            }
            request_body = {
                'albumId': album_id,
                'newMediaItems': [new_media_item],
            }
            response = service.mediaItems().batchCreate(body=request_body).execute()
            print(f'Upload complete: {image.name}')
            
            # Add empty share link for manual addition later
            if image.name not in share_links:
                share_links[image.name] = ""
                print(f'Added empty share link for {image.name} (to be filled manually)')
                
        except httpx.TimeoutException:
            print(f'Timeout while uploading {image.name}. File might be too large.')
            continue
        except Exception as e:
            print(f'Error uploading {image.name}: {str(e)}')
            continue
    
    # Save the updated share links
    write_share_links_file(share_links)
    return share_links


def get_images_names_in_google_album(service, album_id):
    google_files = []
    page_token = None
    while True:
        response = service.mediaItems().search(body={'albumId': album_id, 'pageSize': 100, 'pageToken': page_token}).execute()
        items = response.get('mediaItems', [])
        google_files.extend([item['filename'] for item in items])
        page_token = response.get('nextPageToken')
        if not page_token:
            return google_files


def get_image_paths_in_directory(directory):
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp']
    resource_directory = Path(directory)
    #missing_files_paths = resource_dir.glob('*.jpg')
    image_file_paths = [p for ext in image_extensions for p in resource_directory.glob(f'*{ext}')]
    return image_file_paths


def update_existing_share_links(service, share_links):
    """Update share links for existing albums that don't have proper share links"""
    updated_links = {}
    for album_name, current_link in share_links.items():
        # Check if the current link is a proper share link or just a productUrl
        if current_link and ('photos.app.goo.gl' in current_link or 'photos.google.com/lr/album' in current_link):
            # This is already a share link, keep it
            updated_links[album_name] = current_link
            print(f'Keeping existing share link for {album_name}')
        else:
            # This is likely a productUrl, try to create a proper share link
            print(f'Attempting to create share link for {album_name}')
            album_id = get_album_id_by_album_title(service, album_name)
            if album_id:
                shareable_link = share_album(service, album_id)
                if shareable_link:
                    updated_links[album_name] = shareable_link
                    print(f'Updated share link for {album_name}: {shareable_link}')
                else:
                    updated_links[album_name] = current_link
                    print(f'Failed to create share link for {album_name}, keeping existing link')
            else:
                updated_links[album_name] = current_link
                print(f'Album {album_name} not found, keeping existing link')
    
    return updated_links


def create_and_get_links(local_image_directory):
    os.chdir(WORKING_DIRECTORY)
    service = create_service(CLIENT_SECRET_FILE, API_NAME, API_VERSION, SCOPES)
    token = json.load(open('./token_files/token_photoslibrary_v1.json', 'r'))['token']
    share_links = read_share_links_file()
    
    # First, update existing share links to proper share links
    print("Updating existing share links...")
    share_links = update_existing_share_links(service, share_links)
    
    # Handle 2025+ images by uploading to single "2025" album
    print("Processing 2025+ images...")
    share_links = create_2025_album_and_upload_files(service, token, local_image_directory, share_links)
    
    # Then create new albums and share links for missing 2024 images only
    print("Creating new albums and share links for 2024 images...")
    share_links = create_album_and_upload_files(service, token, local_image_directory, share_links)
    
    return share_links

# Uncomment the line below to run the script
# create_and_get_links(RESOURCE_DIRECTORY)