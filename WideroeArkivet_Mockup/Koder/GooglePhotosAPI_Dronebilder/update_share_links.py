"""
Script to update existing Google Photos share links to work with the current API.
This script will convert productUrl links to proper shareable links that don't require authentication.
"""

import json
import os
from pathlib import Path
from google_apis import create_service
from googleapiclient.errors import HttpError

WORKING_DIRECTORY = '<PATH_TO_REPO>/WideroeArkivet_Mockup/Koder/GooglePhotosAPI_Dronebilder'
CLIENT_SECRET_FILE = './client_secret.json'
API_NAME = 'photoslibrary'
API_VERSION = 'v1'
SCOPES = ['https://www.googleapis.com/auth/photoslibrary.sharing',
          'https://www.googleapis.com/auth/photoslibrary.readonly']


def read_share_links_file():
    share_links_path = Path('./share_links.txt')
    if share_links_path.exists():
        with open(share_links_path, 'r') as f:
            print('Reading share links from file')
            return json.load(f)
    else:
        print('No share_links.txt file found')
        return {}

def write_share_links_file(share_links):
    with open('./share_links.txt', 'w') as f:
        json.dump(share_links, f, indent=2)
    print('Updated share_links.txt file')


def get_album_id_by_album_title(service, album_title):
    """Find album ID by title"""
    response = service.albums().list(pageSize=50).execute()
    albums = response.get('albums', [])
    nextPageToken = response.get('nextPageToken')
    
    while nextPageToken:
        print('Fetching next page of albums...')
        response = service.albums().list(pageSize=50, pageToken=nextPageToken).execute()
        additional_albums = response.get('albums')
        if additional_albums:
            albums.extend(additional_albums)
        nextPageToken = response.get('nextPageToken')
    
    for album in albums:
        if album['title'] == album_title:
            album_id = album['id']
            print(f'Found album {album_title} with id {album_id}')
            return album_id
    
    print(f'Album {album_title} not found')
    return None


def share_album(service, album_id):
    """Create a shareable link for an album"""
    try:
        print(f'Creating share link for album {album_id}...')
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
        print(f'Error sharing album {album_id}: {error}')
        return None


def is_proper_share_link(link):
    """Check if a link is already a proper share link"""
    if not link:
        return False
    return 'photos.app.goo.gl' in link or 'photos.google.com/lr/album' in link


def update_share_links():
    """Update all existing share links to proper shareable links"""
    os.chdir(WORKING_DIRECTORY)
    
    # Create service
    service = create_service(CLIENT_SECRET_FILE, API_NAME, API_VERSION, SCOPES)
    if not service:
        print('Failed to create Google Photos service')
        return
    
    # Read existing share links
    share_links = read_share_links_file()
    if not share_links:
        print('No share links found to update')
        return
    
    print(f'Found {len(share_links)} share links to process')
    
    # Track updates
    updated_count = 0
    failed_count = 0
    already_ok_count = 0
    
    # Process each share link
    for album_name, current_link in share_links.items():
        print(f'\nProcessing: {album_name}')
        print(f'Current link: {current_link}')
        
        if is_proper_share_link(current_link):
            print(f'✓ {album_name} already has a proper share link')
            already_ok_count += 1
            continue
        
        # Try to find the album and create a share link
        album_id = get_album_id_by_album_title(service, album_name)
        if album_id:
            shareable_link = share_album(service, album_id)
            if shareable_link:
                share_links[album_name] = shareable_link
                updated_count += 1
                print(f'✓ Updated {album_name} with new share link')
            else:
                failed_count += 1
                print(f'✗ Failed to create share link for {album_name}')
        else:
            failed_count += 1
            print(f'✗ Album {album_name} not found')
    
    # Save updated links
    if updated_count > 0:
        write_share_links_file(share_links)
    
    # Print summary
    print(f'\n=== SUMMARY ===')
    print(f'Already proper share links: {already_ok_count}')
    print(f'Successfully updated: {updated_count}')
    print(f'Failed to update: {failed_count}')
    print(f'Total processed: {len(share_links)}')


if __name__ == "__main__":
    update_share_links() 