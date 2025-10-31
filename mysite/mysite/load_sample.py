import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile
from bus.views import upload_csv
from django.test import RequestFactory

RF = RequestFactory()

def run():
    path = os.path.join(os.path.dirname(__file__), 'sample_data.csv')
    with open(path, 'rb') as f:
        upload = SimpleUploadedFile('sample_data.csv', f.read(), content_type='text/csv')
        data = {'csv_file': upload}
        # call view function directly via request factory POST
        request = RF.post('/bus/upload-csv/', data={}, **{})
        request.FILES['csv_file'] = upload
        # add session/middleware-ish attrs used by messages
        from django.contrib.messages.storage.fallback import FallbackStorage
        setattr(request, 'session', {})
        messages = FallbackStorage(request)
        setattr(request, '_messages', messages)
        resp = upload_csv(request)
        print('Upload response type:', type(resp))

if __name__ == '__main__':
    run()
