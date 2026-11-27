from aiosmtpd.smtp import SMTP, Envelope, Session


class Handler:
    async def handle_MAIL(
        self,
        server: SMTP,
        session: Session,
        envelope: Envelope,
        address: str,
        mail_options: list[str],
    ) -> str:
        print("MAIL FROM:", address)
        envelope.mail_from = address
        return "250 OK"

    async def handle_RCPT(
        self,
        server: SMTP,
        session: Session,
        envelope: Envelope,
        address: str,
        rcpt_options: list[str],
    ) -> str:
        print("RCPT TO:", address)
        envelope.rcpt_tos.append(address)
        return "250 OK"

    async def handle_DATA(
        self, server: SMTP, session: Session, envelope: Envelope
    ) -> str:
        print("DATA received")
        print("Email content:")
        print(envelope.content.decode("utf-8", errors="replace"))

        return "250 Email accepted"
