"""Content-addressed captures and sealed market datasets. Standard library only."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def immutable_write(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        if path.read_bytes()!=data:
            raise ValueError('immutable artifact conflict: '+str(path))
        return
    # Atomic create without overwriting an artifact created by another process.
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        handle.write(data);temp=Path(handle.name)
    try:
        try:os.link(temp,path)
        except FileExistsError:
            if path.read_bytes()!=data:raise ValueError('concurrent artifact conflict')
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        handle.write(encoded(value));temp=Path(handle.name)
    os.replace(temp,path)


class DatasetStore:
    FILES={'instrument.json','bars.jsonl','actions.json','calendar.json','validation.json'}
    def __init__(self,root):
        self.root=Path(root).resolve()

    def object_path(self,sha):
        self.check_id(sha)
        return self.root/'objects'/sha[:2]/sha

    @staticmethod
    def check_id(value):
        if not isinstance(value,str) or len(value)!=64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('invalid content identifier')

    def capture(self,url,body,*,status=200,content_type='',final_url=None):
        sha=digest(body);immutable_write(self.object_path(sha),body)
        record=dict(url=url,final_url=final_url or url,status=status,content_type=content_type,
                    retrieved_at_utc=utc_now(),sha256=sha,bytes=len(body))
        capture_id=digest(encoded(record))
        immutable_write(self.root/'captures'/(capture_id+'.json'),encoded(record))
        atomic_json(self.root/'cache'/(digest(url.encode())+'.json'),dict(capture_id=capture_id))
        return dict(record,capture_id=capture_id)

    def cached(self,url):
        path=self.root/'cache'/(digest(url.encode())+'.json')
        if not path.exists():return None
        capture_id=json.loads(path.read_text())['capture_id'];self.check_id(capture_id)
        data=(self.root/'captures'/(capture_id+'.json')).read_bytes()
        if digest(data)!=capture_id:raise ValueError('capture metadata integrity failure')
        record=json.loads(data)
        if record['url']!=url:raise ValueError('request cache identity mismatch')
        self.read_capture(dict(record,capture_id=capture_id))
        return dict(record,capture_id=capture_id)

    def read_capture(self,record):
        body=self.object_path(record['sha256']).read_bytes()
        if digest(body)!=record['sha256'] or len(body)!=record['bytes']:
            raise ValueError('raw capture integrity failure')
        return body

    def seal(self,files,metadata):
        if set(files)!=self.FILES:raise ValueError('dataset artifact set mismatch')
        payload=dict(schema='market-dataset-v1',metadata=metadata,
                     files={name:digest(body) for name,body in files.items()})
        dataset_id=digest(encoded(payload));folder=self.root/'datasets'/dataset_id
        for name,body in files.items():immutable_write(folder/name,body)
        immutable_write(folder/'manifest.json',encoded(dict(dataset_id=dataset_id,payload=payload)))
        return dataset_id

    def load(self,dataset_id):
        self.check_id(dataset_id);folder=self.root/'datasets'/dataset_id
        manifest=json.loads((folder/'manifest.json').read_text())
        payload=manifest['payload']
        if manifest['dataset_id']!=dataset_id or digest(encoded(payload))!=dataset_id:
            raise ValueError('dataset manifest integrity failure')
        if set(payload['files'])!=self.FILES:raise ValueError('unrecognised dataset files')
        files={}
        for name,sha in payload['files'].items():
            body=(folder/name).read_bytes()
            if digest(body)!=sha:raise ValueError('dataset file integrity failure: '+name)
            files[name]=body
        for capture in payload['metadata'].get('captures',[]):self.read_capture(capture)
        return manifest,files
