#!/usr/bin/env python3
"""Sync Cloudinary asset folders to the static website's media.json."""
import base64
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

CLOUD = os.environ['CLOUDINARY_CLOUD_NAME']
KEY = os.environ['CLOUDINARY_API_KEY']
SECRET = os.environ['CLOUDINARY_API_SECRET']
ROOT = Path(__file__).resolve().parents[1]


def search(folder, resource_type):
    results = []
    cursor = None
    while True:
        payload = {
            'expression': f'asset_folder="{folder}" AND resource_type={resource_type}',
            'max_results': 500,
            'sort_by': [{'created_at': 'asc'}],
        }
        if cursor:
            payload['next_cursor'] = cursor
        token = base64.b64encode(f'{KEY}:{SECRET}'.encode()).decode()
        req = Request(
            f'https://api.cloudinary.com/v1_1/{CLOUD}/resources/search',
            data=json.dumps(payload).encode(),
            headers={'Authorization': 'Basic ' + token, 'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urlopen(req, timeout=60) as response:
                body = json.load(response)
        except HTTPError as exc:
            raise RuntimeError(f'Cloudinary search failed: HTTP {exc.code}: {exc.read().decode()[:500]}') from exc
        for asset in body.get('resources', []):
            if asset.get('secure_url'):
                results.append(asset['secure_url'])
        cursor = body.get('next_cursor')
        if not cursor:
            break
    return results


def main():
    images = search('Rody2026/Image', 'image')
    videos = search('Rody2026/Video', 'video')
    print(f'Found {len(images)} images and {len(videos)} videos in Cloudinary')
    if not images and not videos:
        raise RuntimeError('No media found. Check asset folder paths and permissions; existing media.json preserved.')
    payload = {
        'years': {
            '2025': {'images': [], 'videos': [], 'youtube': ['cZIF0JP_kL8']},
            '2026': {'images': images, 'videos': videos, 'youtube': []},
        }
    }
    path = ROOT / 'media.json'
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Updated {path.name}')


if __name__ == '__main__':
    main()
