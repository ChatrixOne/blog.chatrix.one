---
title:       "Chatrix.One: A Free Bulgarian XMPP Chat Server"
date:        2019-06-15
lastmod:     2026-12-27
weight:      1
description: "Who runs the Bulgarian XMPP (Jabber) server Chatrix.One, what it costs, what personal data it keeps and how to join, without a phone number or an email address."
tags:        ["xmpp", "news", "service", "communication"]
image:       "/images/posts/bulgarian-xmpp-server/card.jpg"
---

Viktor has decided to try XMPP. The app was easy to choose, but he also needs a server, and there are dozens of them. His account and his contacts will be there, so first he wants to know who runs it, what it costs and what personal data they will keep about him.

Here are the answers for Chatrix.One.

---

## What Is Chatrix.One?

Chatrix.One is a free Bulgarian chat server that has been open to everyone since 2018. Its administrator is in Sofia, the capital of Bulgaria, and the server itself is in the Swiss data centre of ORACLE, in Zurich. It is powered by 100% renewable energy.

You choose an app for your phone, tablet or computer, and you are ready to send messages, files and voice messages, create groups and make voice and video calls. The server is part of the XMPP (Jabber) network, so you can also write to people on other servers, as you do with email.

---

## Who Runs It and What Does It Cost?

Chatrix.One is maintained by [MrEddX](https://github.com/MrEddX), a certified Linux system administrator who likes to keep his own data under control and is happy to offer the same to others. For you the service is free, with no ads and no tracking.

This has a downside that we cannot hide. Everything depends on one person. But even if the server stops one day, the network will continue to exist. You open an account on another server and go on chatting with the same people.

If you would like to help with the costs of the server, you can make a [donation](https://docs.chatrix.one/en/faq/#how-can-i-become-a-sponsor). There is no fixed amount, and with Monero you can donate anonymously. As a thank-you, you get more space for files, and your account will not be deleted, even if you do not use it for a long time.

---

## Contributions to ejabberd and Converse.js

Chatrix.One runs on free software, and MrEddX helps to improve it. [ejabberd](https://github.com/processone/ejabberd) is the server itself, and [Converse.js](https://github.com/conversejs/converse.js) is the app used in our [webchat](https://chatrix.one/webchat/).

- **The code of ejabberd:** MrEddX reports bugs and suggests fixes, and several of them are now part of the code. For example, people on a blocklist [can no longer join rooms](https://github.com/processone/ejabberd/issues/4622) from an account on another server, and [weak passwords are refused](https://github.com/processone/ejabberd/issues/4646) on the web page for changing a password too. You can see [all the reports on GitHub](https://github.com/processone/ejabberd/issues?q=author%3AMrEddX).
- **The Bulgarian translation:** MrEddX has been translating [ejabberd](https://github.com/processone/ejabberd-po/commits?author=MrEddX) and [Converse.js](https://github.com/conversejs/converse.js/commits?author=MrEddX) since 2023.
- **Acknowledgments:** ProcessOne, the company that develops ejabberd, thanks MrEddX in its articles about new versions: for the code in [26.09](https://www.process-one.net/blog/ejabberd-26-09/#a-nameackaacknowledgments) and [26.12](https://www.process-one.net/blog/ejabberd-26-12/#a-nameackaacknowledgments), and for the translation in [23.10](https://www.process-one.net/blog/ejabberd-23-10/#acknowledgments), [26.07](https://www.process-one.net/blog/ejabberd-26-07/#a-nameackaacknowledgments) and others.

---

## What Does the Server Know About You?

- **Who you are:** only what you tell it. To register, you choose a username and a password, and nothing else.
- **What you write:** the server cannot see anything when encryption is on. The keys are on your devices, so not even the administrator can read the messages.
- **Who you chat with:** the server stores your contact list and the time of your last login, and it can see who you write to and when.
- **How long it keeps things:** messages and files are deleted after four weeks. It keeps no log of the IP addresses you connect from. The only exceptions are your first login (30 days, against spam) and break-in attempts.

You will find all the details in the [privacy policy](https://docs.chatrix.one/en/privacy/).

---

## How to Join

Open the guide for your device. It starts with the registration on [chatrix.one](https://chatrix.one) and ends with your first encrypted message:

- [Conversations on Android](/en/posts/conversations-guide/)
- [Monal on iPhone](/en/posts/monal-turorial/)
- [Dino](/en/posts/dino-tutorial/) or [Gajim](/en/posts/gajim-tutorial/) on Linux

Not sure what to choose, or using Windows? Start with [XMPP for Beginners](/en/posts/xmpp-communication/).

> **Three things before you register:**
>
> 1. **Save your password.** Without an email or a phone number, nobody can recover it for you.
> 2. **Turn off your VPN or Tor** while you create the account. Almost all spam bots come from there, so such accounts may be suspended.
> 3. **Answer the welcome bot** within 24 hours, otherwise the account will be suspended and deleted 7 days later.

---

## Good to Know

- **Use your account, at least from time to time.** An account that has not been used for 180 days is deleted. You get a warning 30 days earlier, and logging in is enough to keep it.
- **The rules take about five minutes to read.** You will find them [here](https://docs.chatrix.one/en/terms/). If you are under 16, you need the consent of a parent.
- **Is something not working?** [status.chatrix.one](https://status.chatrix.one) shows whether the problem is with us.
- **We are on the XMPP Providers list** in [Category B](/en/posts/category-a-provider/), because we create new accounts through our website and not directly in the apps. This does not mean in any way that the server lacks features. Quite the opposite. Chatrix.One is one of the well-maintained servers and offers everything you need to communicate in the best possible way.
- **Need technical information?** The server runs on ejabberd, and the technical data is on the [status page](https://docs.chatrix.one/en/status/).

[![Rating of Chatrix.One in XMPP Providers](https://data.xmpp.net/providers/v2/badges/chatrix.one.svg)](https://providers.xmpp.net/provider/chatrix.one/)

---

*First published in 2019, rewritten in December 2026 from the current documentation of the service. Questions? Write to us at admin@chatrix.one.*
