"""Recognize retained capture formats without rewriting native source metadata."""
from urllib.parse import urlparse
from .data_store import encoded,digest

def verified_capture_view(metadata,*,source_sha256,byte_count):
 if metadata.get('sha256')!=source_sha256 or metadata.get('bytes')!=byte_count:raise ValueError('Capture source/length binding mismatch')
 # Reject contradictory status fields rather than prefer a favorable schema.
 if 'status' in metadata and metadata['status']!=200:raise ValueError('Capture HTTP status refused')
 if 'status_code' in metadata and metadata['status_code']!=200:raise ValueError('Capture legacy HTTP status refused')
 if 'success' in metadata and metadata['success'] is not True:raise ValueError('Capture unsuccessful')
 if metadata.get('success') is True and metadata.get('status_code')==200:
  return dict(metadata)
 if metadata.get('status')==200 and metadata.get('capture_id'):
  expected=digest(encoded({k:v for k,v in metadata.items() if k!='capture_id'}))
  if metadata['capture_id']!=expected:raise ValueError('Capture identity mismatch')
  for key in ['url','final_url']:
   u=urlparse(metadata.get(key,''))
   if u.scheme!='https' or u.hostname not in ('nsearchives.nseindia.com','archives.nseindia.com'):raise ValueError('Unsupported source origin for alternate capture schema')
  # Adapter-only view; retained metadata and raw source bytes remain unchanged.
  return dict(metadata,success=True,status_code=200)
 raise ValueError('Unrecognized verified capture format')
