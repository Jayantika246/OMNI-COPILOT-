import os
from dotenv import load_dotenv

load_dotenv()

key = os.getenv('GROQ_API_KEY')
print(f'GROQ_API_KEY is set: {bool(key)}')
if key:
    print(f'Key length: {len(key)}')
    print(f'Key starts with: {key[:10]}...')
else:
    print('WARNING: GROQ_API_KEY is not set!')
