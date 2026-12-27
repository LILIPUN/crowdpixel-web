import json
import os
import sys
import unittest
from email.message import EmailMessage
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'server'))
import mail_transport

class TransportTest(unittest.TestCase):
 def setUp(self):
  self.env=patch.dict(os.environ,{'MAIL_TRANSPORT':'resend','MAIL_FROM':'info@dalstonlabs.es','RESEND_API_KEY':'test-key','RESEND_DOMAIN_VERIFIED':'1','SMTP_USER':'owner@example.net'},clear=True);self.env.start()
 def tearDown(self):self.env.stop()
 def message(self):
  msg=EmailMessage();msg['From']='CrowdPixel <info@dalstonlabs.es>';msg['To']='client@example.com';msg['Reply-To']='info@dalstonlabs.es';msg['Subject']='CrowdPixel Lite';msg['Message-ID']='<test-lead-1@dalstonlabs.es>';msg.set_content('Your requested information.');msg.add_alternative('<p>Your requested information.</p>',subtype='html');return msg
 def test_no_mailbox_password_needed_for_resend(self):self.assertTrue(mail_transport.configured())
 def test_unverified_domain_is_not_ready(self):
  with patch.dict(os.environ,{'RESEND_DOMAIN_VERIFIED':'0'}):self.assertFalse(mail_transport.configured())
 def test_personal_sender_is_not_ready(self):
  with patch.dict(os.environ,{'MAIL_FROM':'owner@example.net'}):self.assertFalse(mail_transport.configured())
 def test_only_public_address_is_in_customer_headers(self):
  class Response:
   def __enter__(self):return self
   def __exit__(self,*_):pass
   def read(self):return b'{"id":"accepted-message"}'
  with patch('urllib.request.urlopen',return_value=Response()) as call:
   mail_transport.deliver(self.message());request=call.call_args.args[0];data=json.loads(request.data)
  self.assertEqual(data['from'],'CrowdPixel <info@dalstonlabs.es>')
  self.assertEqual(data['reply_to'],'info@dalstonlabs.es')
  self.assertNotIn('owner@example.net',json.dumps(data))
  self.assertEqual(request.get_header('Idempotency-key'),'crowdpixel/test-lead-1@dalstonlabs.es')
 def test_unexpected_visible_sender_is_rejected(self):
  msg=self.message();msg.replace_header('From','CrowdPixel <owner@example.net>')
  with self.assertRaises(RuntimeError),patch('urllib.request.urlopen') as call:mail_transport.deliver(msg)
  call.assert_not_called()

if __name__=='__main__':unittest.main()
