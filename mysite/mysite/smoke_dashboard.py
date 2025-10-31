import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from django.test import Client

def run():
    c = Client()
    resp = c.get('/bus/dashboard/?show_roster=1')
    print('STATUS', resp.status_code)
    content = resp.content.decode('utf-8', errors='replace')
    print(content[:4000])

if __name__ == '__main__':
    run()
