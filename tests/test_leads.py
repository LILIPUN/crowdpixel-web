import json
import os
import sys
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'server'))
import app
from emails import customer_email, internal_email


class LeadsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{'LEAD_NOTIFY_TO':'leila@dalstonlabs.es','LITE_PRICING_FILE':str(Path(self.tmp.name)/'prices.json')})
        self.env.start()
        Path(os.environ['LITE_PRICING_FILE']).write_text(json.dumps({'SALA':'Precio prueba SALA','CLUB':'Precio prueba CLUB','STAGE':'Precio prueba STAGE'}))
        self.db=patch.object(app,'DB_PATH',str(Path(self.tmp.name)/'leads.sqlite3'));self.db.start()
        app.initialize()
        self.raw={'kind':'tariff','plan':'SALA','email':'ana@example.com','nombre':'Ana','privacyAccepted':True}

    def tearDown(self):
        self.db.stop();self.env.stop();self.tmp.cleanup()

    def test_validate_rejects_bad_email_consent_and_plan(self):
        for field,value in [('email','bad\r\nBcc: other@example.com'),('email','one@example.com,two@example.com'),('privacyAccepted',False),('plan','UNKNOWN')]:
            with self.subTest(field=field),self.assertRaises(ValueError):
                app.validate(dict(self.raw,**{field:value}))

    def test_contact_requires_message_and_name(self):
        with self.assertRaises(ValueError):app.validate(dict(self.raw,kind='contact',mensaje=''))

    def test_retry_uses_same_outbox_jobs(self):
        lead=app.validate(self.raw);key=str(uuid.uuid4())
        app.enqueue(lead,key);app.enqueue(lead,key)
        # A fresh browser request with identical content also deduplicates.
        self.assertEqual(app.enqueue(lead,str(uuid.uuid4())),key)
        with app.connection() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM leads').fetchone()[0],1)
            self.assertEqual(db.execute('SELECT count(*) FROM outbox').fetchone()[0],2)

    def test_rate_limit_stops_repeated_mail(self):
        for i in range(3):app.enqueue(app.validate(dict(self.raw,nombre=str(i))),str(uuid.uuid4()))
        with self.assertRaises(OverflowError):app.enqueue(app.validate(dict(self.raw,nombre='4')),str(uuid.uuid4()))

    def test_personalized_email_and_exact_selected_price(self):
        for plan,price in [('SALA','Precio prueba SALA'),('CLUB','Precio prueba CLUB'),('STAGE','Precio prueba STAGE')]:
            title,text,html=customer_email(dict(self.raw,plan=plan))
            self.assertEqual(title,f'Tu tarifa de CrowdPixel Lite · Plan {plan}')
            self.assertIn('Hola Ana,',text)
            self.assertIn(price,html)
            self.assertIn('Informe PDF',html)
            self.assertIn('info@dalstonlabs.es',html)
            self.assertNotIn('{{nombre}}',html)

    def test_user_content_cannot_inject_email_html(self):
        lead=dict(self.raw,nombre='<script>alert(1)</script>',mensaje='<img src=x onerror=alert(1)>')
        self.assertNotIn('<script>',customer_email(lead)[2])
        self.assertNotIn('<img src=x',internal_email(lead)[2])

    def test_english_preference_is_saved_and_validated(self):
        lead=app.validate(dict(self.raw,language='en'))
        self.assertEqual(lead['language'],'en')
        key=str(uuid.uuid4());app.enqueue(lead,key)
        with app.connection() as db:
            saved=json.loads(db.execute('SELECT payload FROM leads WHERE id=?',(key,)).fetchone()[0])
        self.assertEqual(saved['language'],'en')
        with self.assertRaises(ValueError):app.validate(dict(self.raw,language='unsupported'))

    def test_english_plan_contact_and_demo_emails(self):
        for kind,plan in [('tariff','SALA'),('tariff','CLUB'),('tariff','STAGE'),('contact','SALA'),('demo','DEMO'),('produced','PRODUCIDO')]:
            with self.subTest(kind=kind,plan=plan):
                subject,text,html=customer_email(dict(self.raw,language='en',kind=kind,plan=plan))
                self.assertIn('Hello Ana,',text)
                self.assertIn('<html lang="en">',html)
                self.assertIn('https://crowdpixel.es/lite/en/',html)
                self.assertNotIn('Hola',text)
                self.assertNotIn('Recibes este mensaje',html)
                self.assertIn('info@dalstonlabs.es',html)
        with patch.dict(os.environ,{'LITE_PRICING_FILE':str(Path(self.tmp.name)/'english-price.json')}):
            Path(os.environ['LITE_PRICING_FILE']).write_text(json.dumps({'SALA':'Importe de prueba (+ IVA) por evento'}))
            self.assertIn('(+ VAT) per event',customer_email(dict(self.raw,language='en'))[1])

    def test_missing_credentials_never_accepts_delivery(self):
        with patch.dict(os.environ,{'SMTP_PASSWORD':''}):self.assertFalse(app.ready())


if __name__=='__main__':unittest.main()
