---
title:       "Conversations on Android: Encrypted Chat Without a Phone Number"
date:        2026-05-09
lastmod:     2026-12-24
description: "Install the Conversations chat app on your Android phone, create a free XMPP account on Chatrix.One and send your first encrypted message. A step-by-step guide with screenshots."
image:       "/images/posts/conversations-guide/card-en.jpg"
tags:        ["guide", "android", "conversations", "xmpp"]
---

Viktor wants to chat with Elena and his other friends on Chatrix.One. Until now, every chat app has asked for his phone number, and then for access to all his contacts. This time Viktor does not want to give either.

Conversations is an open-source app for Android, free on F-Droid. It uses XMPP (Jabber), an open network where everyone chooses their own server. That is why Viktor and Elena can chat even though she uses a different app on her iPhone.

In this guide we will create an account on Chatrix.One, a free Bulgarian XMPP server, install Conversations and send the first encrypted message. You will not need a phone number or an email address. It takes about five minutes.

---

## Step 1 - Get an Invite from the Website

It is easiest to start on the website, not in the app. Open [chatrix.one](https://chatrix.one) on your phone and tap **Create an account**.

On the next page, tick **I am human** and tap **Continue**. By doing this you agree to the [Chatrix.One rules](https://docs.chatrix.one/en/terms/), so read them first.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/site-home-en.webp" alt="The Chatrix.One home page with the Create an account button" caption="Use the browser on the phone where you want the app." >}}
{{< shot src="/images/posts/monal-tutorial/site-verify.webp" alt="The Chatrix.One verification page with the I am human box and the Continue button" caption="This check stops bots that create accounts for spam." >}}
{{< /shots >}}

> **Using a VPN or Tor?** Turn it off while you create the account. The rules do not allow registration from such addresses, because almost all spam bots come from there, and your account may be suspended.

> **Already have an XMPP account?** Install Conversations as described in Step 2, open it and tap **I already have an account**. Log in with your full address and password, then continue from Step 4.

---

## Step 2 - Install Conversations and Accept the Invite

The page with your invite opens. Under **Conversations**, tap **Select**. Then:

1. Choose where to install the app from: **F-Droid** or **Google Play**.
2. When it is installed, go back to the invite page in your browser.
3. Tap the green button **Accept invite using Conversations**.

{{< shots >}}
{{< shot src="/images/posts/conversations-guide/invite-select.webp" alt="The Chatrix.One invite page with the Conversations app and a blue Select button" caption="The website sees that you use Android and suggests the right app." >}}
{{< shot src="/images/posts/conversations-guide/invite-accept.webp" alt="Google Play and F-Droid buttons and a green Accept invite using Conversations button" caption="The buttons are on the same page, so keep it open." >}}
{{< /shots >}}

**F-Droid or Google Play?** [F-Droid](https://f-droid.org/packages/eu.siacs.conversations/) is a store with open-source apps only, and Conversations is free there. On [Google Play](https://play.google.com/store/apps/details?id=eu.siacs.conversations) it is usually a paid app, and buying it supports the developer, [Daniel Gultsch](https://gultsch.de/). From here on, the steps are the same.

The green button hands your invite to the app. Thanks to it, Conversations already knows your server and you do not have to choose one.

---

## Step 3 - Choose a Name and Save Your Password

Conversations asks you for just one thing: a **Username**. It becomes part of your address. If you choose `viktor`, your friends will write to `viktor@chatrix.one`. Tap **Next**.

The app creates the password for you. Tap the eye next to it to see it, and save it **before you tap Next** again.

{{< shots >}}
{{< shot src="/images/posts/conversations-guide/en-username.webp" alt="The Conversations screen with an invite to chatrix.one and the username viktor" caption="Below the field you can see your whole future address." >}}
{{< shot src="/images/posts/conversations-guide/en-password.webp" alt="The account screen in Conversations with the password visible" caption="The password is random and different for every account." >}}
{{< /shots >}}

> **Keep your password in a safe place**, for example in a password manager. You did not give an email or a phone number, so the password is the only proof that the account is yours. You will also need it when you change your phone.

When you see the screen for choosing an **avatar**, your account is ready. Pick a photo or tap **Skip**.

**Forgot to save the password?** Tap the three dots at the top right and choose **Manage accounts**. Open your account and tap the eye again.

---

## Step 4 - Allow Notifications

To get your messages on time, allow two things:

1. **Battery optimizations enabled.** Tap **Next**, then **Allow**. Otherwise Android may stop the app and your messages will be late.
2. **Allow Conversations to send you notifications?** Tap **Allow**.

{{< shots >}}
{{< shot src="/images/posts/conversations-guide/en-battery.webp" alt="A message in Conversations that battery optimizations are enabled" caption="Conversations explains why it is asking." >}}
{{< shot src="/images/posts/conversations-guide/en-background.webp" alt="Android asking whether Conversations may always run in the background" caption="Then Android itself asks. Tap Allow to get your messages without delay." >}}
{{< shot src="/images/posts/conversations-guide/en-notifications.webp" alt="Android asking whether Conversations may send notifications" caption="Without it you will not know when a new message arrives." >}}
{{< /shots >}}

On Android 12 and older, the second question does not appear.

---

## Step 5 - Answer the Welcome Bot

In your list of chats, look for the message from `welcome@chatrix.one`. Do not leave it for later:

{{< welcome-bot >}}In Conversations, open the chat with the bot, tap the lock at the top and choose **Clear text**.{{< /welcome-bot >}}

{{< shots >}}
{{< shot src="/images/posts/conversations-guide/en-lock.webp" alt="The menu under the lock in Conversations with Clear text, OMEMO and OpenPGP" caption="The change is only for this chat. All others stay encrypted." >}}
{{< shot src="/images/posts/conversations-guide/en-bot-done.webp" alt="A reply to the bot with an open lock at the top and the bot's confirmation" caption="Everyone gets a different word. Send the one from your own message." >}}
{{< /shots >}}

---

## Step 6 - Add a Friend and Send Your First Message

1. On the main screen, tap **Start chat**.
2. Tap **+** at the bottom right and choose **Add contact**.
3. Type your friend's address, for example `elena@chatrix.one`, and tap **Add**.

If you installed the app from F-Droid, it also asks for access to the contacts on your phone. You can say no: you will type addresses yourself, and everything else will work the same way.

{{< shots >}}
{{< shot src="/images/posts/conversations-guide/en-plus.webp" alt="The menu of the plus button in Conversations with Add contact at the top" caption="The same menu is also where you create groups." >}}
{{< shot src="/images/posts/conversations-guide/en-add.webp" alt="The Add contact window with the address elena@chatrix.one" caption="Your friend can be on any XMPP server, not only on Chatrix.One." >}}
{{< shot src="/images/posts/conversations-guide/en-chat.webp" alt="An encrypted chat between Viktor and Elena in Conversations" caption="The closed lock at the top shows that the chat is encrypted." >}}
{{< /shots >}}

The chat opens right away. Before you write your first message, look at the lock at the top. When it is closed, the chat is end-to-end encrypted and only you and your friend can read it. Conversations turns encryption on by default.

If you want to know what encryption protects and what it does not, read [XMPP encryption explained](/en/posts/xmpp-encryption-explained/).

---

## Good to Know

- **You can create a group.** The [group chat guide](/en/posts/xmpp-group-chats/) shows how to invite your friends and which settings matter.
- **You can use the same account on a computer.** [Gajim](/en/posts/gajim-tutorial/) and [Dino](/en/posts/dino-tutorial/) are good choices on Linux. Log in with your address and the password you saved in Step 3.
- **Friends with an iPhone can join too.** The [Monal guide](/en/posts/monal-turorial/) is for them.
- **You have voice and video calls.** Start one with the phone icon at the top of the chat.

---

*The screenshots were taken in December 2026 with Conversations 2.21.5 from F-Droid on Android 17, with made-up accounts on a test server. Questions? Write to us at admin@chatrix.one.*
