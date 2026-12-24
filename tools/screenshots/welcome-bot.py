#!/usr/bin/env python3
"""Stand-in for the welcome bot on the FAKE chatrix.one (NUC CT 140, user audit).
Run with /srv/blog-screens/venv/bin/python; password of welcome@ in $BOT_PW.

  welcome-bot.py <user> ask|thanks    send the check question or the final thanks

Unencrypted on purpose, like the real bot. Texts: msg_challenge (without the
house rules) and msg_verified of xmpp-install/src/xmpp-verify-bot.py.
"""
import asyncio
import os
import ssl
import sys

import slixmpp

DOMAIN = "chatrix.one"
WORD = "lantern"
TEXT = {
    "ask": "Hi {user}, welcome to {domain}!\n\nQuick check that you're a person and not a spam bot: "
           "reply to this message with the word\n\n    {word}\n\n"
           "Please send the reply unencrypted: if your app shows a lock or OMEMO for this chat, "
           "turn it off here. I'm a bot and can't read encrypted messages. This only affects this "
           "chat; your other chats stay encrypted.",
    "thanks": "Thanks, you're verified! Full speed and this server's group chats are now unlocked. "
              "Your app will reconnect in a moment to apply that. I'll remove myself from your "
              "contacts now. Enjoy!",
}


async def main(user, kind):
    bot = slixmpp.ClientXMPP(f"welcome@{DOMAIN}/bot", os.environ["BOT_PW"])
    bot.ssl_context.check_hostname = False  # loopback test server, self-signed
    bot.ssl_context.verify_mode = ssl.CERT_NONE
    bot.connect(host="127.0.0.1", port=5322)
    await bot.wait_until("session_start", timeout=20)
    bot.send_message(mto=f"{user}@{DOMAIN}", mtype="chat",
                     mbody=TEXT[kind].format(user=user, domain=DOMAIN, word=WORD))
    await asyncio.sleep(1)
    await bot.disconnect()


if len(sys.argv) != 3 or sys.argv[2] not in TEXT:
    sys.exit(__doc__)
asyncio.run(asyncio.wait_for(main(*sys.argv[1:]), 40))
print(f"{sys.argv[2]} sent")
