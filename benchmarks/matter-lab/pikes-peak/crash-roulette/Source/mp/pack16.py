"""Compact the two volume textures at build time. Decode once during boot."""
from base64 import b64decode, b64encode
import gzip
from io import BytesIO
import json


def _volume(data, stride):
    # Delta each byte lane independently, including both bytes of each half.
    # Uint8Array wraparound reverses the subtraction without floating point.
    src = gzip.decompress(b64decode(data, validate=True))
    assert src and len(src) % stride == 0
    delta = src[:stride] + bytes((a-b) & 255 for a, b in zip(src[stride:], src))
    out = BytesIO()
    with gzip.GzipFile(fileobj=out, mode='wb', compresslevel=9, mtime=0) as stream:
        stream.write(delta)
    return b64encode(out.getvalue()).decode('ascii')


def apply(s):
    marker = 'const packed={'
    boot = 'assets[k]=new Uint8Array(await new Response(stream).arrayBuffer());delete packed[k]'
    assert s.count(marker) == s.count(boot) == 1
    start = s.index(marker) + len(marker) - 1
    assets, length = json.JSONDecoder().raw_decode(s[start:])
    for key, stride in [('sky', 8), ('puffs', 2)]:
        assets[key] = _volume(assets[key], stride)
    s = s[:start] + json.dumps(assets, separators=(',', ':')) + s[start+length:]
    return s.replace(boot, '''const data=assets[k]=new Uint8Array(await new Response(stream).arrayBuffer());
    const stride=k==='sky'?8:k==='puffs'?2:0;
    if(stride)for(let i=stride;i<data.length;i++)data[i]+=data[i-stride];
    delete packed[k]''')
