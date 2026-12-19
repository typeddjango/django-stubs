from __future__ import annotations

from email.headerregistry import Address
from email.message import EmailMessage as StdlibEmailMessage
from email.mime.image import MIMEImage
from email.mime.text import MIMEText
from typing import Any, assert_type

from django.core.mail import send_mail
from django.core.mail.message import EmailMessage

message = EmailMessage()
assert_type(message, EmailMessage)
assert_type(message.message(), StdlibEmailMessage)

message.attach("myfilename", "mycontent", "text/plain")

mime_text = MIMEText("mytext")
assert_type(mime_text, MIMEText)
message.attach(mime_text)

mime_image = MIMEImage(b"mydata", "png")
assert_type(mime_image, MIMEImage)
message.attach(mime_image)
assert_type(message.attachments, list[Any])

# The built-in backends accept `Address` objects in any address field
address = Address(display_name="Jane Doe", addr_spec="jane@example.com")
EmailMessage(from_email=address, to=[address], cc=[address], bcc=[address], reply_to=[address])
send_mail("subject", "body", None, [address])
