---
title: "Monal on iPhone: Encrypted Chat Without a Phone Number"
date: 2026-06-05
lastmod: 2026-12-24
description: "Install the Monal chat app on your iPhone, create a free XMPP account on Chatrix.One and send your first encrypted message. A step-by-step guide with screenshots."
tags: ["ios", "iphone", "xmpp", "monal", "privacy", "chat", "tutorial"]
image: "/images/posts/monal-tutorial/card.jpg"
---

Elena's friends chat on Chatrix.One and want her to join them. They use Conversations, but that app is only for Android, and Elena has an iPhone.

Nobody needs a new phone. Monal is a free, open-source chat app for iPhone and iPad that uses the same network, XMPP (Jabber). Elena can chat with her friends even though their apps are different.

In this guide we will create an account on Chatrix.One, a free Bulgarian XMPP server, install Monal and send the first encrypted message. You will not need a phone number or an email address. It takes about five minutes.

---

## Step 1 - Get an Invite from the Website

Registration on Chatrix.One starts on the website, not in the app. Open [chatrix.one](https://chatrix.one) on your iPhone and tap **Create an account**.

On the next page, tick **I am human** and tap **Continue**. By doing this you agree to the [Chatrix.One rules](https://docs.chatrix.one/en/terms/), so read them first.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/site-home-en.webp" alt="The Chatrix.One home page with the Create an account button" caption="Use the browser on your iPhone, because the invite opens the app." >}}
{{< shot src="/images/posts/monal-tutorial/site-verify.webp" alt="The Chatrix.One verification page with the I am human box and the Continue button" caption="This check stops bots that create accounts for spam." >}}
{{< /shots >}}

> **Using a VPN or Tor?** Turn it off while you create the account. The rules do not allow registration from such addresses, because almost all spam bots come from there, and your account may be suspended.

> **Already have an XMPP account?** Install [Monal from the App Store](https://apps.apple.com/us/app/monal-xmpp-chat/id317711500), go through the intro and log in with your full address and password. Then continue from Step 6.

---

## Step 2 - Install Monal and Accept the Invite

The page with your invite opens. Find **Monal** in the list of apps and tap **Select**. Then:

1. Tap **Download on the App Store** and install Monal.
2. Go back to the browser **without opening Monal** from the App Store.
3. Tap the green button **Accept invite using Monal**.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/06-monal-select.png" alt="Monal in the list of apps with a blue Select button" caption="There are other apps in the list. For iPhone, choose Monal, the app with the dove." >}}
{{< shot src="/images/posts/monal-tutorial/10-accept-invite.png" alt="The invite page with an App Store button and a green Accept invite using Monal button" caption="Both buttons are on the same page, so keep it open." >}}
{{< /shots >}}

The green button hands your invite to Monal. Without it, the server will not accept the registration.

---

## Step 3 - Decide What Others Can See

Monal asks for permission to send you notifications. Tap **Allow**, otherwise you will not know when a new message arrives.

A short intro follows. Tap **Next** until you reach the **Settings** screens. Every switch there is on, and you decide which ones stay on:

- **Send message receipts**: your contacts see that their message has arrived.
- **Send read receipts**: they see that you have read it.
- **Send typing notifications**: they see that you are typing.
- **Send last interaction time**: they see when you last opened the app.
- **Accept incoming calls from strangers**: people who are not in your contacts can call you.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/14-privacy-settings-1-scrolled.png" alt="The Settings screen in Monal with four activity switches turned on" caption="If you turn any of these off, your messages will still arrive as usual." >}}
{{< shot src="/images/posts/monal-tutorial/15-privacy-settings-2.png" alt="The Settings screen in Monal with the switches for messages and calls from strangers" caption="Keep the upper switch on until you finish Step 5." >}}
{{< /shots >}}

> **Important:** do not turn off **Accept incoming messages from strangers** yet. Without it, Monal will not show you the message from our welcome bot, and if you do not answer the bot, your account will be suspended.

On the last screen, tap **Close**.

---

## Step 4 - Choose an Address and a Password

Monal opens the **Register** form with the server **chatrix.one** already filled in. Type a username, then your password twice, and tap **Register with chatrix.one**.

The username becomes part of your address. If you choose `elena`, your friends will write to `elena@chatrix.one`.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/18-register-form.png" alt="The Register form in Monal with the server chatrix.one and the username monal" caption="Type only the name, without the @ and the server." >}}
{{< shot src="/images/posts/monal-tutorial/20-success.png" alt="The Success! message with the new address monal@chatrix.one" caption="This is the address to give to your friends." >}}
{{< /shots >}}

When you see **Success!**, your account is ready. Tap **Close**.

> **Keep your password in a safe place**, for example in a password manager. You did not give an email or a phone number, so the password is the only proof that the account is yours. If you forget it, you will have to create a new account.

**Do you see a login screen instead of the form?** Go back to the invite page in your browser and tap **Accept invite using Monal** once more.

---

## Step 5 - Answer the Welcome Bot

On the **Chats** screen, look for the message from `welcome@chatrix.one`. Do not leave it for later:

{{< welcome-bot >}}In Monal, open the chat with the bot and look at the lock at the top right. If it is closed, tap it and choose **Yes, deactivate encryption**.{{< /welcome-bot >}}

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/24-welcome-message-1.png" alt="A message with useful links from chatrix.one in Monal and an open lock at the top right" caption="This is what an open lock looks like. This message is from the server itself and needs no answer." >}}
{{< /shots >}}

Once you have answered the bot, you can turn off messages from strangers if you like.

---

## Step 6 - Add a Friend and Send Your First Message

1. On the **Chats** screen, tap the icon with two people at the top right. The **Contacts** list opens.
2. Tap the icon of a person with a small **+**.
3. Type your friend's address, for example `ivan@chatrix.one`, and tap **Add**.

{{< shots >}}
{{< shot src="/images/posts/monal-tutorial/21-chats-empty.png" alt="The empty Chats screen in Monal with the contacts icon at the top right" caption="Your contacts are behind the small icon at the top right." >}}
{{< shot src="/images/posts/monal-tutorial/23-add-contact.png" alt="The screen for adding a contact in Monal with the address dino@chatrix.one" caption="Your friend can be on any XMPP server, not only on Chatrix.One." >}}
{{< shot src="/images/posts/monal-tutorial/26-first-message.png" alt="A chat in Monal with one sent message and a closed lock at the top right" caption="Every encrypted message has a small lock of its own." >}}
{{< /shots >}}

**Permission Requested** means that your request is on its way. Your friend has to accept it.

Before you write your first message, look at the lock at the top right. When it is closed, the chat is end-to-end encrypted and only you and your friend can read it. Monal turns encryption on by default. If the lock is open, tap it to close it.

If you want to know what encryption protects and what it does not, read [XMPP encryption explained](/en/posts/xmpp-encryption-explained/).

---

## Good to Know

- **You can use the same account on a computer.** [Gajim](/en/posts/gajim-tutorial/) and [Dino](/en/posts/dino-tutorial/) are good choices on Linux. Older encrypted messages will stay only on your phone, and new ones will arrive on both devices.
- **You have voice and video calls.** Start one with the phone icon at the top of the chat.
- **The contact request and encryption are separate things.** Accepting the request lets you both see when the other is online. The lock shows whether the chat is encrypted.

---

*The app screenshots were taken with Monal 6.4.20 on an iPhone, and the website ones in December 2026. At that time we also compared the labels in the app with the source code of version 6.4.24, and they are the same. Questions? Write to us at admin@chatrix.one.*
