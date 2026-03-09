import services.ollama_service as s
import json

raw='{"a":"hello}'
print('indexes:')
for i,ch in enumerate(raw):
    print(i, repr(ch))
print('raw:', raw)
clean=s._clean_json_response(raw)
print('cleaned:', clean)
extract=s._extract_json_block(clean)
print('extracted:', extract)
fixed=s._fix_common_json_errors(clean)
print('fixed:', fixed)
balanced=s._balance_quotes(clean)
print('balanced single:', balanced)
balanced2=s._balance_quotes(fixed)
print('balanced after fix:', balanced2)
from json import JSONDecoder
try:
    print('load fixed:', json.loads(fixed))
except Exception as e:
    print('load fixed error', e)
try:
    decoder=JSONDecoder()
    obj,idx=decoder.raw_decode(fixed)
    print('raw decode object', obj, 'idx', idx)
except Exception as e:
    print('raw decode error', e)
